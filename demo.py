from pathlib import Path
import csv,json,statistics
from model import scenario

if __name__=='__main__':
    out=Path('results'); out.mkdir(exist_ok=True); report={}
    for fault in (None,'network_ok','encoder_ok','safety_ok','power_ok'):
        name=fault or 'nominal'; rows=scenario(fault)
        with (out/(name+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
        periods=[r['synthetic_period_us'] for r in rows]
        report[name]={'max_following_error_mm':max(r['following_error_mm'] for r in rows),
            'synthetic_period_mean_us':statistics.mean(periods),
            'synthetic_period_peak_to_peak_us':max(periods)-min(periods),
            'fault_onset_state':rows[1600]['state'],'final_state':rows[-1]['state']}
    report['evidence']='Synthetic timing stimulus, not EtherCAT jitter or DC measurements'
    (out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
