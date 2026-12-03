import csv, re, json
from pathlib import Path
from collections import Counter

ROOT = Path(r'D:/xuexi/yanjiusheng/非平稳')
SUPP = ROOT / 'ASOC_reframe/supplementary_A.tex'
OUT = ROOT / 'corpus_audit'
VERSION = '2.0'
FREEZE_DATE = '2026-11-27'
FIELDS = ['Family','Axis1','Axis2','Axis3','Grade','Layer']
FIELD_MAP = {'Family':'family','Axis1':'axis1','Axis2':'axis2','Axis3':'axis3','Grade':'grade','Layer':'layer'}
TARGET_REFS = [34,48,40,19,22,27,81,63,29,67,50,38,82,68,69,66,87,97,3,95,103,91,88,93,94,90,101,89,99,98,100,96,83,92,75,71,6]
CHANGES = {(38,'Family'):'F1', (50,'Family'):'F1', (34,'Axis2'):'trend-seasonal'}

def parse_a1():
    rows=[]
    for line in SUPP.read_text(encoding='utf-8').splitlines():
        s=line.strip()
        if not (s.startswith(r'\texttt{') and ' & [' in s):
            continue
        s=s.replace(r'\hspace{0pt}','').rstrip(' \\').strip()
        p=[x.strip() for x in s.split(' & ')]
        if len(p)!=8:
            raise ValueError(f'Expected 8 columns, got {len(p)}: {p}')
        m=re.fullmatch(r'\\texttt\{(.+)\}',p[0])
        if not m:
            raise ValueError(f'Bad key cell: {p[0]}')
        key=m.group(1).replace(r'\_','_')
        ref=int(re.fullmatch(r'\[(\d+)\]',p[1]).group(1))
        rows.append({'row_index':len(rows)+1,'citation_key':key,'ref':ref,
                     'family':p[2],'axis1':p[3],'axis2':p[4],
                     'axis3':p[5],'grade':p[6],'layer':p[7]})
    assert len(rows)==98 and len({r['ref'] for r in rows})==98 and len({r['citation_key'] for r in rows})==98
    return rows

def write_csv(path, fieldnames, rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fieldnames,lineterminator='\n')
<<<<<<< HEAD
        w.writeheader(); w.writerows(rows)
=======
        w.writeheader(); w.writerows(rows)
>>>>>>> 35388daf15c8950e80411e5022694b9cb81dcdc5

def change_row(r):
    v2=dict(r)
    for field in FIELDS:
        v2[FIELD_MAP[field]]=CHANGES.get((r['ref'],field),r[FIELD_MAP[field]])
    return v2

def rule_for(ref, field, final):
    special = {
      (38,'Family'): 'F-2.1-F-2.4; 12.1; 13.2',
      (50,'Family'): 'F-2.1-F-2.4; 12.1; 13.4',
      (34,'Axis2'): '7.3-7.4; 13.9',
      (75,'Family'): 'F-1.2; F-3; 11.1; 12.1; 13.5',
      (81,'Family'): 'F-3 condition 3; 13.6',
      (66,'Layer'): '10.1; 10.5; 13.7',
      (91,'Layer'): '10.1; 13.8',
    }
    if (ref,field) in special:
        return special[(ref,field)]
    return {
      'Family':'F-1; F-2-F-5',
      'Axis1':'6.1-6.6',
      'Axis2':'7.1-7.6',
      'Axis3':'8.1-8.7',
      'Grade':'9.1-9.4',
      'Layer':'10.1-10.5; 12.1'
    }[field]

def rationale(ref, field, value):
    special = {
      (38,'Family'): 'EMD is an external preprocessing decomposition; separately predicted components enter the forecasting task and no joint optimisation with the learner is reported (F1, not F3).',
      (50,'Family'): 'MEMD is invoked before the forecasting stage; modal components are reconstructed after separate handling, with no evidence of joint optimisation (F1, not F3).',
      (34,'Axis2'): 'ICEEMDAN exposes IMFs and a residual, not complex coefficients or a phase-bearing spectral object; the wave-height application domain does not establish spectral-phase content (trend-seasonal).',
      (75,'Family'): 'The central contribution is a hypernetwork adaptation package without a single declared removal-and-restoration coordinate; a learned representation or L1 result does not convert it to F2 or F3 (F4).',
      (75,'Layer'): 'HTSF is compared with corresponding base forecasters on the same forecasting task and reports metrics; this is an L1 direct treatment comparison, while the family remains F4.',
      (81,'Family'): 'TAFAS is retained as an identity/no-removal anchor in the adaptation lineage; no target-series structure is removed (F2).',
      (81,'Layer'): 'With/without-adaptation evidence establishes a design-encoded applicability condition, not a removal-versus-identity contrast; therefore L3 rather than L1.',
      (66,'Layer'): 'A leakage-safe decomposition protocol is compared with the ordinary protocol under a common downstream model and metrics, satisfying L1 at source level even when a method row displays "--".',
      (91,'Layer'): 'The controlled detrending comparison supports L1 only for anomaly detection; condition 5 bars transferring that result to forecasting benefit.',
    }
    if (ref,field) in special:
        return special[(ref,field)]
    if field=='Family':
        return {
          'F1':'An explicit decomposition runs outside the predictor and its components feed a separately described downstream learner.',
          'F2':'The source instantiates a normalisation/restoration mechanism or an explicit identity/no-removal anchor.',
          'F3':'The decomposition is model-internal or jointly optimised with the prediction objective.',
          'F4':'The central contribution is evidence, evaluation or auxiliary adaptation without a single established contract coordinate.',
          'F2+F4':'The source independently supports a normalisation mechanism and a distinct evidence role.',
          'F5 (out-of-family)':'The central object is alignment rather than removal of a target-series structure.'
        }[value]
    if field=='Axis1':
        return {
          'component-level':'Named modes or trend-seasonal components are the removal or consumption units.',
          'global-instance':'One statistic or map is estimated over the whole input instance.',
          'local-slice':'Statistics or maps are estimated on local slices or patches within an instance.',
          'frequency-band':'Explicit spectral bands are the removal or processing units.',
          'none':'The identity/no-removal coordinate receives none by Rule 6.1.',
          'n/a (evidence)':'The F4 evidence role has no single mechanism coordinate; the three-axis evidence marker applies together.',
          'n/a (out-of-family)':'The alignment anchor lies outside the mechanism contract.',
          'n/a':'The dual-role row has no single mechanism coordinate.'
        }[value]
    if field=='Axis2':
        return {
          'trend-seasonal':'Modes, level, trend or seasonal structure are separated without an explicit phase-bearing spectral object.',
          'position-scale':'The removed object is a location, scale or affine statistic.',
          'spectral-phase':'The source explicitly represents complex spectral coefficients or phase-bearing frequency content.',
          'none':'The identity/no-removal coordinate receives none by Rule 7.1.',
          'alignment (out-of-family)':'Alignment is the out-of-family object.',
          'n/a (evidence)':'The F4 evidence role has no single mechanism coordinate; the three-axis evidence marker applies together.',
          'n/a':'The dual-role row has no single mechanism coordinate.'
        }[value]
    if field=='Axis3':
        return {
          'component-recombination':'Separately handled components are summed, concatenated or structurally recombined.',
          'affine':'Stored location and scale state are restored through an affine map.',
          'state-recursion':'Restoration recursively propagates an observed level, difference or state.',
          'frequency-band-recomposition':'Predicted spectral bands are inverse-transformed and recomposed.',
          'distribution-parameter':'Restoration is expressed through a distribution or quantile parameter map.',
          'identity':'The identity/no-removal coordinate receives identity by Rule 8.1.',
          'n/a (evidence)':'The F4 evidence role has no single mechanism coordinate; the three-axis evidence marker applies together.',
          'n/a (out-of-family)':'The alignment anchor lies outside the mechanism contract.',
          'n/a':'The dual-role row has no single mechanism coordinate.'
        }[value]
    if field=='Grade':
        return {
          'I':'The restoration map has an exact analytic inverse using stored input state.',
          'II':'Restoration is learned, partial or data-dependent but is not a full re-prediction.',
          'III':'The removed content is re-predicted or structurally recombined.',
          '-':'No restoration grade applies because the row has no applicable restoration coordinate.'
        }[value]
    if field=='Layer':
        return {
          'L1':'The six-slot L1 gate is complete: evaluated task, treatment, comparator, metric, reported result and source location.',
          'L2':'The source supplies mechanism, taxonomy or application explanation without a controlled measurement.',
          'L3':'The design encodes an applicability condition but does not supply the direct treatment contrast required by L1.',
          'L4':'The source contributes evaluation, leakage, benchmark, reproducibility or drift methodology.',
          '--':'The source contributes only a mechanism, algorithm or application example and satisfies none of L1-L4.'
        }[value]
<<<<<<< HEAD
    raise ValueError((field,value))
=======
    raise ValueError((field,value))
>>>>>>> 35388daf15c8950e80411e5022694b9cb81dcdc5

def main():
    v1=parse_a1()
    by_ref={r['ref']:r for r in v1}
    by_key={r['citation_key']:r for r in v1}
    v2=[change_row(r) for r in v1]
    v2_by_key={r['citation_key']:r for r in v2}

    source='supplementary_A.tex Table A1 (pre-v2 snapshot)'
    write_csv(OUT/'frozen_assignment_v1.csv',
      ['row_index','citation_key','ref','family','axis1','axis2','axis3','grade','layer','source','exported_date'],
      [{**r,'source':source,'exported_date':FREEZE_DATE} for r in v1])

    v2_rows=[]
    for a,b in zip(v1,v2):
        out={'row_index':a['row_index'],'citation_key':a['citation_key'],'ref':a['ref']}
        for field in FIELDS:
            out[FIELD_MAP[field]+'_v1']=a[FIELD_MAP[field]]
        for field in FIELDS:
            out[FIELD_MAP[field]+'_v2']=b[FIELD_MAP[field]]
        out.update(version=VERSION,freeze_date=FREEZE_DATE,source_v1=source)
        v2_rows.append(out)
    write_csv(OUT/'frozen_assignment_v2.csv',
      ['row_index','citation_key','ref']+[f+'_v1' for f in ['family','axis1','axis2','axis3','grade','layer']]+[f+'_v2' for f in ['family','axis1','axis2','axis3','grade','layer']]+['version','freeze_date','source_v1'],
      v2_rows)

    blind=[]
    for r in csv.DictReader(open(ROOT/'blind_coding_round1.csv',encoding='utf-8-sig')):
        blind.append(r)
    assert len(blind)==222 and {(r['citation_key'],r['field']) for r in blind}=={(by_ref[ref]['citation_key'],f) for ref in TARGET_REFS for f in FIELDS}
    blind_map={(r['citation_key'],r['field']):r for r in blind}

    adj=[]; round2=[]
    for ref in TARGET_REFS:
        a=by_ref[ref]; b=change_row(a)
        for field in FIELDS:
            key=a['citation_key']; fmap=FIELD_MAP[field]
            old=a[fmap]; final=b[fmap]; bl=blind_map[(key,field)]['label']
            rule=rule_for(ref,field,final); why=rationale(ref,field,final)
            adj.append({'citation_key':key,'field':field,'frozen_v1':old,'blind_label':bl,
                        'rule_applied':rule,'final_v2':final,'rationale':why})
            round2.append({'citation_key':key,'field':field,'label':final,'confidence':'high',
                           'rule_applied':rule,'rationale':why,'replay_mode':'deterministic_rule_replay'})
    assert len(adj)==222
    write_csv(OUT/'adjudication_table.csv',['citation_key','field','frozen_v1','blind_label','rule_applied','final_v2','rationale'],adj)
    write_csv(ROOT/'blind_coding_round2.csv',['citation_key','field','label','confidence','rule_applied','rationale','replay_mode'],round2)

    src=ROOT/'corpus_audit/coding_adjudication_targets.csv'
    targets=list(csv.DictReader(open(src,encoding='utf-8-sig')))
    base_fields=list(targets[0].keys())
    extras=['final_family','final_axis1','final_axis2','final_axis3','final_grade','final_layer','adjudication_status','adjudication_date','version']
    for r in targets:
        ref=int(r['ref']); b=change_row(by_ref[ref])
        for field in FIELDS: r['final_'+FIELD_MAP[field]]=b[FIELD_MAP[field]]
        r['adjudication_status']='closed'; r['adjudication_date']=FREEZE_DATE; r['version']=VERSION
    write_csv(src,base_fields+extras,targets)

    counts={
      'version':VERSION,'freeze_date':FREEZE_DATE,'rows':len(v2),
      'family':dict(Counter(r['family'] for r in v2)),
      'axis1':dict(Counter(r['axis1'] for r in v2)),
      'axis2':dict(Counter(r['axis2'] for r in v2)),
      'axis3':dict(Counter(r['axis3'] for r in v2)),
      'grade':dict(Counter(r['grade'] for r in v2)),
      'layer':dict(Counter(r['layer'] for r in v2))
    }
    (OUT/'v2_counts.json').write_text(json.dumps(counts,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('generated',len(v1),len(v2),len(adj),len(round2),'targets',len(targets))
    print(json.dumps(counts,indent=2,ensure_ascii=False))

if __name__=='__main__':
<<<<<<< HEAD
    main()

=======
    main()

>>>>>>> 35388daf15c8950e80411e5022694b9cb81dcdc5
