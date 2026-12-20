"""Fail closed if an audited release inventory has unknown or recent publication dates."""
from datetime import datetime,timezone
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import check_age

def gate(items,now):
    if not isinstance(items,list) or not items:raise ValueError('empty release inventory')
    for item in items:
        for field in ('name','version','source','published'):
            if not isinstance(item.get(field),str) or not item[field].strip():raise ValueError('unknown '+field)
        if not item['source'].startswith('https://'):raise ValueError('missing evidence URL')
        check_age(item['published'],now)
if __name__=='__main__':
    try:
        gate(json.loads(Path(sys.argv[1]).read_text()),datetime.now(timezone.utc))
    except (IndexError,ValueError,TypeError,AttributeError,OSError) as exc:
        sys.exit('BLOCKED: '+str(exc))
    print('All supplied timestamps are at least 168 hours old. Verify origins and completeness separately.')
