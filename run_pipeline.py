import argparse#Accepts command-line arguments
import sys#Exits the program with a status code
import webbrowser#Opens the dashboard in a web browser
from pathlib import Path#Handles file and directory paths
from src.analyzer import CardioRiskProfiler
from src.ingestion import ingest,write_audit_log,write_clean_csv
from src.visualizer import (plot_correlation_and_slope,plot_distribution_regimes,plot_scatter,write_dashboard)

def main():
    ap=argparse.ArgumentParser(description='Cardiovascular risk profiling pipeline')#create argument parser
    ap.add_argument('--input',required=True)#Path of the original patient dataset
    ap.add_argument('--output-dir',required=True)#Directory where cleaned data and audit log are saved
    ap.add_argument('--report-dir',required=True)#	Directory where figures and dashboard are saved
    args=ap.parse_args()#reads the arguments supplied by the user and stores them in the args object.

    out,rep=Path(args.output_dir),Path(args.report_dir)#Converts the output directory paths into Path objects.
    (rep/'figures').mkdir(parents=True,exist_ok=True)
    out.mkdir(parents=True,exist_ok=True)#These statements create the required directories.

    print('[1/4] ingesting raw patient records...')
    try:
        clean,rejected,flagged=ingest(args.input)#call ingest()
    except FileNotFoundError as e:
        print(f'ERROR :{e}')
        return 1
    print(f'    clean={len(clean)} rejected={len(rejected)} flagged={len(flagged)}')#Displays the number of records in each category.
    write_clean_csv(clean,out/'clean_heart_failure.csv')#Saves the valid patient records into a cleaned CSV file.
    write_audit_log(rejected,flagged,len(clean),out/'cardio_clinical_audit.log')#Creates an audit log

    print('[2/4] Profiling cardiac risk....')
    prof=CardioRiskProfiler().load_from_csv(out/'clean_heart_failure.csv').score_risk()#Creating the profiler object
    print('     ' + prof.summary_report())#Generating the summary report
    d_old,d_hr=prof.compute_cohens_d('Oldpeak'),prof.compute_cohens_d('MaxHR')
    print(f'     Cohen d:Oldpeak={d_old:.2f},MaxHR={d_hr:.2f}')
    print(f'     Cohen d verified with np.allclose:',prof.check_cohens_d())

    print('[3/4] Saving figures .....')
    figs=rep/'figures'
    plot_scatter(prof.df,figs/'primary_envelope.png')#Generates a scatter plot using the analyzed dataset.
    plot_correlation_and_slope(prof.df,figs/'correlation_heatmap.png')
    plot_distribution_regimes(prof.df,figs/'distribution_regimes.png')

    print('[4/4] writing interactive dashboard...')
    write_dashboard(prof.df,rep/'interactive_dashboard.html')#This calls the write_dashboard() function.
    webbrowser.open((rep/'interactive_dashboard.html').resolve().as_uri())#Opening the dashboard automatically
    print('Done.')
    return 0

if __name__=='__main__':
    sys.exit(main())