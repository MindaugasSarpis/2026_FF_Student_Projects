"""Connection Scan Algorithm (Dibbelt et al. 2013).

A "connection" is one vehicle going from one stop to the next stop, e.g. trolleybus 2 leaves stop A
at 08:30:00 and arrives at stop B at 08:31:30. One day of timetable is about 228,000 connections.
Going through that list once, in time order, finds the fastest journey including changes.
All times are seconds after midnight. Stops and trips are numbered 0, 1, 2, ...
"""
import numpy as np

INF = float("inf")


def make_network(con, stop_index, footpaths, transfer_s=0):
    #con - table of connections from gtfs.connections_for_day
    #stop_index - dictionary stop_id -> stop number
    #footpaths[s] - list of (nearby stop, walking seconds) for stop s
    #transfer_s - minimum time to change from one vehicle to another
    net = {}
    net["n_stops"] = len(stop_index)
    net["footpaths"] = footpaths
    net["transfer_s"] = transfer_s

    #giving every trip a number 0, 1, 2, ... and remembering its route (line)
    trip_number = {}
    net["trip_ids"] = []
    net["route_of_trip"] = []
    trip_ids = con["trip_id"].tolist()
    route_ids = con["route_id"].tolist()
    for i in range(len(trip_ids)):
        if trip_ids[i] not in trip_number:
            trip_number[trip_ids[i]] = len(net["trip_ids"])
            net["trip_ids"].append(trip_ids[i])
            net["route_of_trip"].append(route_ids[i])
    net["n_trips"] = len(net["trip_ids"])

    con = con.copy()
    con["trip"] = con["trip_id"].map(trip_number)
    con["dep_stop"] = con["dep_stop"].map(stop_index)
    con["arr_stop"] = con["arr_stop"].map(stop_index)

    #forward search: earliest departure first. If two connections leave at the same second,
    #the one that arrives first goes first (so a change at that very second is not missed)
    forward = con.sort_values(["dep_s", "arr_s", "seq"], kind="stable")
    #reverse search: latest arrival first
    reverse = con.sort_values(["arr_s", "dep_s", "seq"], ascending=False, kind="stable")
    #plain lists are much faster than pandas in the loops below
    net["fwd"] = {}
    net["rev"] = {}
    for column in ["dep_stop", "arr_stop", "dep_s", "arr_s", "trip", "board", "alight"]:
        net["fwd"][column] = forward[column].tolist()
        net["rev"][column] = reverse[column].tolist()
    #departure times as a numpy array, for a quick search of the first bus I can catch
    net["fwd_dep"] = np.array(net["fwd"]["dep_s"])
    return net


def earliest_arrival(net, start, to_dest, t_leave, walk_all_s=INF):
    #only the arrival time from earliest_journey
    arrival, legs = earliest_journey(net, start, to_dest, t_leave, walk_all_s)
    return arrival


def earliest_journey(net, start, to_dest, t_leave, walk_all_s=INF):
    """Forward search: "I leave at t_leave, when am I there, and how?"

    start      - {stop: time I can be standing there} (after walking from home)
    to_dest    - {stop: seconds to walk from that stop to the destination}
    walk_all_s - seconds to walk all the way instead
    Returns (arrival time, list of legs). A leg is ("walk", from_stop, to_stop, seconds) or
    ("ride", trip, first_connection, last_connection). from_stop None = home, to_stop None = destination.
    """
    f = net["fwd"]
    ready = [INF] * net["n_stops"]    #earliest time I can be at each stop, ready to board
    how = [None] * net["n_stops"]     #how I got there (one leg, see above)
    best = t_leave + walk_all_s       #earliest arrival at the destination so far
    best_stop = None                  #last stop of the best journey so far
    best_leg = None                   #and the leg that got me to that stop

    #stops I can walk to from home (at most max_access_m)
    for s in start:
        ready[s] = start[s]
        how[s] = ("walk", None, s, start[s] - t_leave)
        if s in to_dest and start[s] + to_dest[s] < best:
            best = start[s] + to_dest[s]
            best_stop = s
            best_leg = how[s]
    #one short walk (max_transfer_m) to a neighbouring stop is allowed at the start, e.g. to cross the
    #street to the other platform. The same at the end of the journey, and in latest_departure.
    for s in start:
        for nb, w in net["footpaths"][s]:
            t = start[s] + w
            if t < ready[nb]:
                ready[nb] = t
                how[nb] = ("walk", None, nb, t - t_leave)
                if nb in to_dest and t + to_dest[nb] < best:
                    best = t + to_dest[nb]
                    best_stop = nb
                    best_leg = how[nb]

    on_trip = [False] * net["n_trips"]     #am I sitting on this trip?
    boarded_at = [None] * net["n_trips"]   #connection where I got on
    #skip all connections that leave before I can be at any stop (binary search in the sorted times)
    t_first = min(start.values()) if start else t_leave
    first = int(np.searchsorted(net["fwd_dep"], t_first))
    for i in range(first, len(f["dep_s"])):
        if f["dep_s"][i] >= best:
            break  #every later bus leaves after I could already be there
        trip = f["trip"][i]
        #can I catch this bus here?
        if not on_trip[trip] and f["board"][i] and ready[f["dep_stop"][i]] <= f["dep_s"][i]:
            on_trip[trip] = True
            boarded_at[trip] = i
        if not on_trip[trip] or not f["alight"][i]:
            continue
        t = f["arr_s"][i]
        s = f["arr_stop"][i]
        ride = ("ride", trip, boarded_at[trip], i)
        #get off here and walk to the faculty
        if s in to_dest and t + to_dest[s] < best:
            best = t + to_dest[s]
            best_stop = s
            best_leg = ride
        #get off here and change to another bus
        if t + net["transfer_s"] < ready[s]:
            ready[s] = t + net["transfer_s"]
            how[s] = ride
        #get off, walk to a nearby stop
        for nb, w in net["footpaths"][s]:
            walk_leg = ("walk", s, nb, w, ride)  #keeps the ride: how[s] may be replaced later
            if nb in to_dest and t + w + to_dest[nb] < best:
                best = t + w + to_dest[nb]
                best_stop = nb
                best_leg = walk_leg
            if t + max(w, net["transfer_s"]) < ready[nb]:
                ready[nb] = t + max(w, net["transfer_s"])
                how[nb] = walk_leg

    if best_stop is None:  #walking all the way is fastest (or nothing works)
        if best < INF:
            return best, [("walk", None, None, walk_all_s)]
        return best, []

    #follow the legs back from the destination to home
    legs = [("walk", best_stop, None, to_dest[best_stop])]
    leg = best_leg
    while True:
        if leg[0] == "walk" and len(leg) == 5:  #walked between stops after a ride
            legs.append(leg[:4])
            leg = leg[4]
        elif leg[0] == "walk":                  #the first walk from home
            legs.append(leg)
            break
        else:                                   #a ride: continue from the stop where I got on
            legs.append(leg)
            leg = how[f["dep_stop"][leg[2]]]
    legs.reverse()
    return best, legs


def latest_departure(net, to_dest, deadline, earliest=0):
    """Reverse search: "I must be there by the deadline. When must I be at each stop?"

    Returns a list: for every stop, the latest time I can be standing there and still make it
    (-inf if impossible). Same rules as the forward search.
    """
    r = net["rev"]
    latest = [-INF] * net["n_stops"]      #latest time to be at the stop (start of my journey)
    latest_off = [-INF] * net["n_stops"]  #latest time to get OFF a vehicle at the stop and still make it

    #stops I can walk from to the destination (directly, or via one nearby stop)
    for s in to_dest:
        t = deadline - to_dest[s]
        latest[s] = max(latest[s], t)
        latest_off[s] = max(latest_off[s], t)
        for nb, w in net["footpaths"][s]:
            latest[nb] = max(latest[nb], t - w)
            latest_off[nb] = max(latest_off[nb], t - w)

    on_trip = [False] * net["n_trips"]  #True = staying on this trip still gets me there in time
    for i in range(len(r["arr_s"])):
        if r["arr_s"][i] > deadline:
            continue
        if r["arr_s"][i] < earliest:
            break
        trip = r["trip"][i]
        if not on_trip[trip] and r["alight"][i] and r["arr_s"][i] <= latest_off[r["arr_stop"][i]]:
            on_trip[trip] = True
        if not on_trip[trip] or not r["board"][i]:
            continue
        t = r["dep_s"][i]   #I can board here at time t
        s = r["dep_stop"][i]
        latest[s] = max(latest[s], t)
        latest_off[s] = max(latest_off[s], t - net["transfer_s"])
        for nb, w in net["footpaths"][s]:
            latest[nb] = max(latest[nb], t - w)
            latest_off[nb] = max(latest_off[nb], t - max(w, net["transfer_s"]))
    return latest
