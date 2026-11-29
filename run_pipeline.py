import argparse
import sys
import webbrowser
from pathlib import Path
from src.analyzer import CardioRiskProfiler
from src.ingestion import ingest,write_audit_log,write_clean_csv
from src.visualizer import (plot_correlation_and_slope,plot_distribution_regimes,plot_scatter,write_dashboard)

def main():
    ap=argparse.ArgumentParser(description='Cardiovascular risk profiling pipeline')
    ap.add_argument('--input',required=True)
    ap.add_argument('--output-dir',required=True)
    ap.add_argument('--report-dir',required=True)
    args=ap.parse_args()

    out,rep=Path(args.output_dir),Path(args.report_dir)
    (rep/'figures').mkdir(parents=True,exist_ok=True)
    out.mkdir(parents=True,exist_ok=True)

    print('[1/4] ingesting raw patient records...')
    try:
        clean,rejected,flagged=ingest(args.input)
    except FileNotFoundError as e:
        print(f'ERROR :{e}')
        return 1
    print(f'    clean={len(clean)} rejected={len(rejected)} flagged={len(flagged)}')
    write_clean_csv(clean,out/'clean_heart_failure.csv')
    write_audit_log(rejected,flagged,len(clean),out/'cardio_clinical_audit.log')

    print('[2/4] Profiling cardiac risk....')
    prof=CardioRiskProfiler().load_from_csv(out/'clean_heart_failure.csv').score_risk()
    print('     ' + prof.summary_report())
    d_old,d_hr=prof.compute_cohens_d('Oldpeak'),prof.compute_cohens_d('MaxHR')
    print(f'     Cohen d:Oldpeak={d_old:.2f},MaxHR={d_hr:.2f}')
    print(f'     Cohen d verified with np.allclose:',prof.check_cohens_d())

    print('[3/4] Saving figures .....')
    figs=rep/'figures'
    plot_scatter(prof.df,figs/'primary_envelope.png')
    plot_correlation_and_slope(prof.df,figs/'correlation_heatmap.png')
    plot_distribution_regimes(prof.df,figs/'distribution_regimes.png')

    print('[4/4] writing interactive dashboard...')
    write_dashboard(prof.df,rep/'interactive_dashboard.html')
    webbrowser.open((rep/'interactive_dashboard.html').resolve().as_uri())
    print('Done.')
    return 0

if __name__=='__main__':
    sys.exit(main())