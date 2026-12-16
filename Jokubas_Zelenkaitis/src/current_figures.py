"""Rebuild figures 08–11 from the dated release snapshot."""
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from dashboard_data import load_current_assets, RESULTS_DIR

def render():
    _,g,c,t,_=load_current_assets()
    for i,(slug,title) in enumerate([
        ('gdp_growth','Real GDP growth · Annualized quarterly change (%)'),
        ('cpi_monthly_change','Monthly CPI change · Seasonally adjusted (%)'),
        ('treasury_yields','U.S. Treasury par yields (%)'),
        ('yield_spread','10-year minus 2-year Treasury yield (basis points)')],8):
        fig,ax=plt.subplots(figsize=(11,4.7),layout='constrained')
        blue,teal='#164FCA','#00776F'
        if i==8:
            ax.bar(g.quarter,g.iloc[:,1],color=blue)
        elif i==9:
            ax.bar(c.month,c.iloc[:,1],label='Headline',color=teal)
            ax.plot(c.month,c.iloc[:,2],label='Core',marker='o',color=blue)
            ax.legend()
        else:
            if i==10:
                for j,label,color,dash in [(3,'10-year',blue,'-'),(2,'2-year',teal,'--'),(1,'3-month','#863B91',':')]:
                    ax.plot(t.date,t.iloc[:,j],dash,label=label,color=color)
                ax.legend(ncol=3)
            else:
                ax.plot(t.date,t.iloc[:,4]*100,color=teal)
                ax.axhline(0,color='#334455',ls='--')
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%b'))
            ax.set_xlabel(f"{t.date.min():%d %b %Y} – {t.date.max():%d %b %Y}")
        ax.set_title(title,loc='left',pad=18,color='#10233F',weight='bold')
        ax.grid(axis='y',color='#d6dfeb')
        ax.set_axisbelow(True)
        ax.spines[['top','right']].set_visible(False)
        fig.savefig(RESULTS_DIR/f'{i:02}_current_{slug}.png',dpi=150)
        plt.close(fig)

if __name__=='__main__':
    render()
