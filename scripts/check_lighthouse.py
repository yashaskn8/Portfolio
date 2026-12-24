import json,sys
data=json.load(open(sys.argv[1]))
scores={k:round(v['score']*100,1) if v['score'] is not None else None for k,v in data['categories'].items()}
print(scores)
failed=[k for k in ['performance','accessibility','best-practices','seo'] if scores.get(k) is None or scores[k]<95]
if failed:raise SystemExit('Scores under target: '+str(failed))
