from house import *
structure()
for module in ['garden','salon','suite','patisserie','west']:
    if Path('art/'+module+'.py').exists():
        __import__(module).build()
Path('src/blocks.json').write_text(json.dumps(blocks))
save()
