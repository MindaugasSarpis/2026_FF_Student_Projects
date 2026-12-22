# Presentation outline (about 7 minutes, 8 slides)

Each slide: one message as the title, one figure, at most three short lines of text. Numbers come from `results/`.

1. **How long to get to a 9:00 lecture at Saulėtekis?**
   Who cares: everyone in this room. Two questions: from anywhere in the city, and from the VU dorms.

2. **Data: the city's own bus timetable**
   GTFS from stops.lt (the same format Google Maps uses). 1,543 stops, about 11,900 trips (single bus runs) per weekday, week of 7 Dec 2026.
   Show 3 lines of `stop_times.txt`, so people see what the raw data looks like.

3. **Method: scan every bus connection once**
   A connection = one bus going from one stop to the next (about 228,000 per day).
   Picture: a list of connections sorted by time, arrows "you can catch this one / you can't".
   Forward = "I leave at 8:10, when am I there?" Backward = "I must be there at 9:00, when do I leave?"
   Walking 4.5 km/h × 1.3, change at least 1 min.

4. **Figure 1: the map.**
   Median city stop: 51 min to allow; 12% of stops within 30 min. Antakalnis 18 min, Centras 35, Lazdynai 54, Naujoji Vilnia 70.
   Point at the dorm numbers.

5. **Figure 2: Monday = Friday**
   I expected weekdays to differ. They do, but only from 10:00. The 9:00 commute is identical.

6. **Figure 3: the saw-tooth**
   Leaving one minute later can make the trip up to 13 min longer from Olandų g.: you just missed the bus.
   Olandų g. and Baltupiai vary most (32–40 and 40–48 min): their first buses come only every 26–35 and 14–28 min.

7. **Figure 4: when to leave**
   The table of leave-by times. Walk if you live on Saulėtekis.

8. **How sure am I? (Figure 5 + limitations)**
   Change time moves leave-by times by under 1 min. But from Olandų g. the next trolleybus arrives 4 seconds too late,
   so walking at 5 km/h or a door 50 m further east moves the leave-by time by 10 min: a knife edge.
   Scheduled times, not real delays: these are the latest times, not safe ones.
   Reproducible: `python rebuild.py` rebuilds everything, tests check the algorithm against the raw timetable.

Backup slide: one printed journey (`results/itineraries_monday.txt`), e.g. Čiurlionio g. 1 → trolleybus 4 at 08:17 → change to trolleybus 2 at Karaliaus Mindaugo tiltas at 08:30 → arrive 08:54, to show it matches the stops.lt timetable.
