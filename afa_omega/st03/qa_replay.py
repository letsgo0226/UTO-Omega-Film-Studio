"""Minimal offline sanity tests for ST03 plan, metrics and local video evidence.

Run: python3 -I qa_replay.py --plan shot_plan.json --metrics reference_metrics.json
No network, rendering, payment, publishing or GitHub Actions.
"""
import argparse
import hashlib
import json
from pathlib import Path

REFERENCE_SHA='e1dfe3c410f0a10a1db843be1b8374ec934203b08d961ef163a98312fae596c0'

def verify(plan,metrics):
    assert plan['project']=='AFA-OMEGA-ST03-00'
    assert plan['status']=='proposed_director_review_only'
    assert plan['reference_video_sha256']==metrics['reference_mp4_sha256']==REFERENCE_SHA
    assert plan['duration_seconds']==30
    assert plan['existing_fps']==12 and plan['proposed_animation_fps']==24
    assert plan['duration_seconds']*plan['proposed_animation_fps']==720
    assert len(plan['shots'])==5 and len(metrics['segments'])==5
    assert [s['start_second'] for s in plan['shots']]==[0,6,12,18,24]
    assert [s['end_second'] for s in plan['shots']]==[6,12,18,24,30]
    assert [x['range'] for x in metrics['segments']]==[[0,71],[72,143],[144,215],[216,287],[288,359]]
    assert metrics['video_frames']==360 and metrics['fps']==12
    assert metrics['metrics_are_aesthetic_scores'] is False
    assert 'new_shots_rendered' in plan['not_yet']
    assert 'release' in plan['approvals'] and 'finances' in plan['approvals']
    for shot in plan['shots']:
        assert all(shot[k] for k in ('composition','acting','camera','sound','review_question'))
    return {'passed':True,'checked_shots':5,'reference_sha256':REFERENCE_SHA,'release_ready':False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan',type=Path,required=True)
    p.add_argument('--metrics',type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(verify(json.loads(a.plan.read_text()),json.loads(a.metrics.read_text())),sort_keys=True))
if __name__=='__main__':main()
