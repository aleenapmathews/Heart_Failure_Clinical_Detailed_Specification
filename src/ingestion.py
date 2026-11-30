import csv#to read and write csv file
import statistics#for median
from datetime import datetime#to get the current date and time
cols=['Age','Sex','ChestPainType','RestingBP','Cholesterol','FastingBS','RestingECG','MaxHR','ExerciseAngina','Oldpeak','ST_Slope','HeartDisease']#This list contains the 12 column names of the Heart Disease dataset.
int_cols=['Age','RestingBP','Cholesterol','FastingBS','MaxHR','HeartDisease']#These columns will be converted from strings into integers.
categories={
    'Sex':{'M','F'},
    'ChestPainType':{'TA','ATA','NAP','ASY'},
    'RestingECG':{'Normal','ST','LVH'},
    'ExerciseAngina':{'Y','N'},
    'ST_Slope':{'Up','Flat','Down'}
}#specifies perrmitted values for each column

def parse_record(fields):#validate patient record and convert its value to data types
    if len(fields)!=len(cols):#more or less than 12 column value error occured
        raise ValueError(f'Expected {len(cols)} fields, got {len(fields)}')
    row=dict(zip(cols,fields))
    for col,allowed in categories.items():#checkd values belong to the permittes sets
        if row[col] not in allowed:
            raise ValueError(f'Invalid value for {col}: {row[col]!r}')
    for col in int_cols:#converting values from strings to integers
        row[col]=int(row[col])
    row['Oldpeak']=float(row['Oldpeak'])#convert oldpeak to float
    #validation
    if not 18<=row['Age']<=100:
        raise ValueError(f'Age {row["Age"]} out of range(18-100)')
    if not 50<=row['RestingBP']<=250:
        raise ValueError(f'RestingBP {row["RestingBP"]} out of range(50-250)')
    if row['Cholesterol']<0:#cholesterol cant be negative.zero cholestrol is not rejected it is flagged for later median
        raise ValueError('negative Cholesterol')
    return row

def ingest(path):#separate records into 3 categories.
    clean,reject,flagged=[],[],[]#flag=records that need special attention
    try:
        f=open(path,'rb')#binary read mode
    except FileNotFoundError:
        raise FileNotFoundError(f'File not found: {path}') from None
    with f:
        f.readline()
        for line_no,raw in enumerate(f,start=2):#read from line2
            try:
                line=raw.decode('utf-8').strip()#convert bytes to string.strip() remmove leading and trailing whitespace,newline char
                row=parse_record(line.split(','))
            except UnicodeDecodeError:#if line cant be decoded it is rejected
                reject.append((line_no,'invalid encoding'))
            except ValueError as e:
                reject.append((line_no,str(e)))
            else:
                clean.append(row)
                if row['Cholesterol']==0:#zero cholestrol case
                    flagged.append((line_no,'zero cholesterol (median-imputed later)'))
    return clean,reject,flagged

def write_clean_csv(rows,path):#saves valid rd to new csv
    with open(path,'w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=cols)#creates csv writer that writes dictionary records using the specified column names.
        writer.writeheader()
        writer.writerows(rows)

def write_audit_log(rejected,flagged,n_clean,path):#creates an audit log containing information about the data-cleaning process.
    with open(path,'w',encoding='utf-8') as f:
        print(f'Cardio clinical audit-{datetime.now():%Y-%m-%d %H:%M-%S}',file=f)
        print(f'Clean records:{n_clean}',file=f)
        print(f'Rejected records:{len(rejected)}',file=f)
        print(f'Flagged records:{len(flagged)}',file=f)
        for line_no,reason in rejected:
            print(f'REJECTED line {line_no}:{reason}',file=f)
        for line_no,reason in flagged:
            print(f'FLAGGED line{line_no},{reason}',file=f)
