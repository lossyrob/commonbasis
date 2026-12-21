"""Reproduce a return with an unresolved lead behind a completed inbox scan.

Use a trusted standalone executable and temporary local SQLite projects.
The fixture assumes schema 4 behavior, including a 20-thread default page.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


def local_env(home):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIMPLEX_')}
    env['SIMPLEX_HOME'] = str(home)
    return env


def run(binary, home, mode, count, reports=False):
    home.mkdir(mode=0o700)
    env = local_env(home)

    def cli(*args):
        cmd = [binary, '--backend', 'local', '--project', 'handoff', *args]
        response = subprocess.run(cmd, cwd=home, env=env, capture_output=True, timeout=30)
        if response.returncode:
            raise RuntimeError(response.stderr.decode())
        return json.loads(response.stdout)

    def publish(base, name, ids, source, passage):
        change = {
            'project': project, 'base': base,
            'claim': {'id': name, 'kind': 'proof', 'text': passage, 'scope': 'build 8'},
            'inputs': [{'receipt': r, 'disposition': 'incorporated', 'reason': 'Checked against record.'}
                       for r in ids],
            'evidence': [{'source': source, 'revision': '8', 'passage': passage,
                          'sha256': hashlib.sha256(passage.encode()).hexdigest()}],
            'reason': 'Read report', 'holds': passage, 'unknown': 'Later activity',
            'next': 'Check for updates before acting.',
        }
        path = home / 'change.json'
        path.write_text(json.dumps(change), encoding='utf-8')
        preview = cli('preview', path)
        assert cli('publish', path, '--digest', preview['digest'])['revision'] == base + 1
        path.unlink()

    project = cli('project', 'create', 'handoff')['id']
    inputs = {}
    for n, region in enumerate(('east', 'west')):
        passage = f'{region} passed a live restore for build 8.'
        receipt = cli('note', passage, '--source', region, '--revision', '8')['receipt']
        publish(n, region, [receipt], region, passage)
        inputs[region] = receipt

    extra = ['--challenges', inputs['east']] if mode == 'linked' else []
    finding = cli('note', 'The east worker replayed a recorded restore. No live restore ran for build 8.',
                  '--source', 'worker.log', '--revision', '8', *extra)
    lead = finding['receipt']
    unresolved = [lead]
    if mode != 'single':
        reply = cli('note', 'The build 8 east worker was in replay mode.', '--corroborates', lead)
        unresolved.append(reply['receipt'])
    other = [cli('note', f'Inventory shard {i} received.')['receipt'] for i in range(count)]
    publish(2, 'inventory', other, 'inventory', f'All {count} inventory shards arrived.')
    page = cli('inbox', '--limit', '2')
    through = page['through']
    seen = list(page['receipts'])
    while page['next_cursor']:
        page = cli('inbox', '--cursor', page['next_cursor'])
        assert page['through'] == through
        seen.extend(page['receipts'])
    assert [r['receipt'] for r in seen] == [*inputs.values(), *unresolved, *other]
    state = cli('view')
    assert state['through'] == through
    empty = cli('inbox', '--after', str(through))
    assert not empty['receipts'] and not empty['next_cursor']
    assert not cli('find', '--source', 'worker.log', '--at', state['pin'])['ids']
    trace = cli('trace', 'east', '--at', state['pin'])
    challenges = trace['records']['east']['challenges']
    assert any(c['receipt'] == lead for c in challenges) == (mode == 'linked')
    assert not state['claims']['west']['challenges']
    assert challenges == state['claims']['east']['challenges']
    assert not set(unresolved).intersection(state['considered'])
    assert set(state['considered']) == {*inputs.values(), *other}
    assert all(r['state'] == 'pending' for r in seen)
    assert state['unlinked_pending'] == int(mode == 'single')
    assert len(state['threads']) == 20 and state['next_cursor'], 'Expected a 20-thread default page'

    def contains(page):
        return any(lead in [t['original']['receipt'], *[r['receipt'] for r in t['replies']]]
                   for t in page['threads'])

    assert not contains(state)
    page = state
    pages = 1
    recovered = contains(page)
    while page['next_cursor']:
        page = cli('view', '--cursor', page['next_cursor'])
        assert page['pin'] == state['pin']
        pages += 1
        recovered |= contains(page)
    assert recovered
    focused = cli('view', lead, '--at', state['pin'])
    assert focused['pin'] == state['pin'] and contains(focused)
    if reports:
        page = cli('reports', '--pending', '--limit', '1', '--at', state['pin'])
        pending = []
        while True:
            assert page['pin'] == state['pin']
            pending.extend(page['reports'])
            if not page['next_cursor']:
                break
            page = cli('reports', '--cursor', page['next_cursor'])
        assert [r['arrival']['receipt'] for r in pending] == unresolved
        assert all(r['coverage'] == 'none' for r in pending)
        assert pending[0]['open_challenges'] == (['east'] if mode == 'linked' else [])
        selected = cli('reports', lead, '--at', state['pin'])
        assert selected['reports'] == pending[:1]

        # A review between shifts can settle the report while leaving east challenged.
        publish(3, 'east-replay', [lead], 'worker.log', 'No live restore ran for build 8 in east.')
        assert cli('reports', lead, '--at', state['pin']) == selected
        current = cli('reports', lead)['reports'][0]
        assert current['coverage'] == 'whole'
        assert current['open_challenges'] == (['east'] if mode == 'linked' else [])
        remaining = cli('reports', '--pending')['reports']
        assert [r['arrival']['receipt'] for r in remaining] == (
            unresolved if mode == 'linked' else unresolved[1:])
    # New work after the scan must still reach the next shift. The pin stays historical.
    later = cli('note', 'The inventory archive has been copied.')
    delta = cli('inbox', '--after', str(through))
    assert [r['receipt'] for r in delta['receipts']] == [later['receipt']]
    assert not delta['next_cursor']
    assert cli('view', lead, '--at', state['pin']) == focused
    return {'case': mode, 'through': through, 'unlinked_pending': state['unlinked_pending'],
            'challenge_on_east': bool(challenges), 'view_pages': pages}


if __name__ == '__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('binary', type=Path)
    arg.add_argument('--count', type=int, default=20)
    arg.add_argument('--reports', action='store_true', help='Also check #112 report discovery')
    opt = arg.parse_args()
    if not __debug__ or opt.count < 20:
        arg.error('Use assertions and at least 20 inventory reports.')
    binary = opt.binary.resolve(strict=True)
    if any(part.casefold() == 'simplex-install' for part in binary.parts):
        arg.error('Use a standalone build outside simplex-install.')
    with tempfile.TemporaryDirectory() as parent:
        version = json.loads(subprocess.check_output(
            [binary, 'version'], cwd=parent, env=local_env(parent), timeout=30))
        if version['install'] is not None:
            arg.error('Use a standalone build.')
        build = {key: version[key] for key in ('commit', 'tree', 'schema')}
        for case in ('single', 'replied', 'linked'):
            result = run(binary, Path(parent) / case, case, opt.count, opt.reports)
            print(json.dumps(dict(result, **build, reports=opt.reports)), flush=True)
