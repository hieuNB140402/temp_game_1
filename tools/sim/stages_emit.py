import json

def emit(o, ind=0):
    sp = '  ' * ind
    if isinstance(o, dict):
        if not o: return '{}'
        items = []
        for k, v in o.items():
            if k == 'enemyPool':
                items.append('%s  %s: [%s]' % (sp, json.dumps(k), ', '.join(json.dumps(x) for x in v)))
            else:
                items.append('%s  %s: %s' % (sp, json.dumps(k), emit(v, ind + 1)))
        return '{\n' + ',\n'.join(items) + '\n' + sp + '}'
    if isinstance(o, list):
        if not o: return '[]'
        items = ['%s  %s' % (sp, emit(x, ind + 1)) for x in o]
        return '[\n' + ',\n'.join(items) + '\n' + sp + ']'
    return json.dumps(o, ensure_ascii=False)

if __name__ == '__main__':
    import sys
    d = json.load(open(sys.argv[1]))
    sys.stdout.write(emit(d) + '\n')
