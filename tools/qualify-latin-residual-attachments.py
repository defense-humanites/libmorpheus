#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Qualify the residual attachment repairs natively; lexical evidence stays private."""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
import os
from pathlib import Path

spec=importlib.util.spec_from_file_location('prefix',Path(__file__).with_name('qualify-latin-prefix-alternates.py'))
prefix=importlib.util.module_from_spec(spec);spec.loader.exec_module(prefix)
spec=importlib.util.spec_from_file_location('repair',Path(__file__).with_name('repair-latin-residual-attachments.py'))
repair=importlib.util.module_from_spec(spec);spec.loader.exec_module(repair)
primary=prefix.primary;changed=prefix.changed;review=prefix.review;native=prefix.native;supines=prefix.supines
EXPECTED_COUNTS={'repaired_records':32,'repaired_lemma_blocks':24}
PERFECT_SYSTEM=(0,3,5,6,7)


def one_deletion(longer,shorter):
    """True when the shorter stem is the longer one with a single contiguous run of letters removed."""
    longer=longer.translate(None,b'_^-');shorter=shorter.translate(None,b'_^-')
    if len(shorter)>=len(longer):return False
    head=0
    while head<len(shorter) and longer[head]==shorter[head]:head+=1
    tail=0
    while tail<len(shorter)-head and longer[-1-tail]==shorter[-1-tail]:tail+=1
    return head+tail>=len(shorter)


def replaced_records(before,after):
    """Exactly paired replacements under the same lemma and record class: a perfstem or pp4 stem differing by one contiguous run of letters, or a present whose class alone changes from conj3 to conj2."""
    old=review.probe.definitions(before);new=review.probe.definitions(after)
    removed=Counter(old-new);added=Counter(new-old)
    parse=lambda counter:[(lemma,line.split()[0][4:],line.split()[1],tuple(line.split()[2:]))
                          for (lemma,line),count in sorted(counter.items()) for _ in range(count)]
    gone,came=parse(removed),parse(added)
    record_class=lambda kind:b'present' if kind.startswith(b'conj') else kind
    if len(gone)!=len(came) or Counter((l,record_class(k)) for l,_,k,_ in gone)!=Counter((l,record_class(k)) for l,_,k,_ in came):
        raise ValueError('residual attachment replacement pairs differ')
    if any(f for _,_,_,f in gone+came):
        raise ValueError('residual attachment repair touches a flagged record')
    defective={(l,record_class(k)):(s,k) for l,s,k,_ in gone}
    for lemma,stem,kind,_ in came:
        old_stem,old_kind=defective[(lemma,record_class(kind))]
        if kind.startswith(b'conj'):
            if stem!=old_stem or (old_kind,kind)!=(b'conj3',b'conj2'):
                raise ValueError('residual attachment reclass is not conj3 to conj2 on the same stem')
        elif not (one_deletion(old_stem,stem) or one_deletion(stem,old_stem)):
            raise ValueError('residual attachment stem does not pair with its defective record')
    return gone,came


def base_lemma(lemma):
    """A native preverb composition reports the preverb with its notation before a hyphen; the block lemma follows it."""
    return lemma.rsplit('-',1)[-1] if '-' in lemma else lemma


def defective_only_losses(delta_path,repaired_lemmas,reclassed_lemmas=frozenset()):
    """Count LISTALL forms no longer recognized whose every former reading came from a repaired block: a perfect-system reading of a reattached stem, or any reading of a reclassed present, direct or composed with a native preverb."""
    counts=Counter();tenses=Counter();origins=Counter()
    for line in delta_path.read_bytes().splitlines():
        row=json.loads(line)
        if row['rebuilt_count'] or not row['curated_count']:continue
        readings=[tuple(r['signature']) for r in row['removed'] for _ in range(r['multiplicity'])]
        foreign=Counter((r[2],r[7],hashlib.sha256(r[1].encode()).hexdigest()[:16],len(r[1]),len(row['form'])) for r in readings
                        if base_lemma(r[1]).encode() not in repaired_lemmas
                        or (r[7] not in PERFECT_SYSTEM and base_lemma(r[1]).encode() not in reclassed_lemmas))
        if foreign:
            raise ValueError('residual attachment repair loses a recognized form outside the defective readings: '
                             'pos,tense,lemma-sha,lengths counts %s' % sorted(foreign.items()))
        counts['forms']+=1;counts['readings']+=len(readings)
        for r in readings:
            tenses[str(r[7])]+=1;origins['native_preverb_composition' if '-' in r[1] else 'direct']+=1
    return {'counts':dict(counts),'readings_by_tense':dict(sorted(tenses.items())),'readings_by_origin':dict(sorted(origins.items())),
            'scope':'forms whose only readings came from the defective perfect or supine stems, or the reclassed present stems, of repaired blocks, directly or through native preverb composition; no lexical value published'}


def prepare(args):
    paths={n:getattr(args,n) for n in ('report','candidate','headers','tei')}
    receipts={'report':primary.REPORT_SHA,'candidate':changed.reproduction.candidate.CANDIDATE_SHA,
              'headers':review.RECEIPTS['headers'],'tei':review.RECEIPTS['tei']}
    if args.forms is not None:paths['forms']=args.forms;receipts['forms']=prefix.FORMS_SHA
    if any(native.digest(p)!=receipts[n] for n,p in paths.items()):
        raise ValueError('residual attachment input receipt differs')
    report=json.loads(args.report.read_bytes())
    if report['changed_definition_source_review']['changed_definition_lemmas']!=59:
        raise ValueError('residual attachment report scope differs')
    target=changed.loss.private_target(args.output,[*paths.values(),args.native,args.library,args.baseline,args.tools])
    target.mkdir(mode=0o700)
    baseline_indexes={n:native.digest(args.baseline/'Latin/steminds'/n) for n in changed.reproduction.candidate.INDEXES}
    indexes={n:native.digest(args.native/'Latin/steminds'/n) for n in baseline_indexes}
    if indexes!=changed.reproduction.candidate.INDEXES:
        raise ValueError('residual attachment original native receipt differs')
    recovery=repair.prepare(args.candidate,args.headers,args.tei,target/'after.stems')
    if any(recovery['counts'].get(k)!=v for k,v in EXPECTED_COUNTS.items()):
        raise ValueError('residual attachment counts differ from the qualified trial')
    before=args.candidate.read_bytes();after=(target/'after.stems').read_bytes()
    gone,came=replaced_records(before,after)
    trial_indexes=native.build_trial(args.baseline,target/'after.stems',args.tools,target/'trial')
    if any(trial_indexes[n]!=indexes[n] for n in ('nomind','nomind.lindex')):
        raise ValueError('residual attachment repair changes nominal indexes')
    cells,classes=prefix.family_cells(came)
    defective_cells,_=prefix.family_cells(gone)
    forms=sorted({c[0] for c in cells});defective_forms=sorted({c[0] for c in defective_cells})
    native.write_private(target/'forms',b''.join(f+b'\n' for f in forms+defective_forms))
    first=review.sibling('repair-latin-first-conjugation')
    rows,_,_=first.source_rows(args.headers,args.tei)
    headers={review.probe.digest(json.dumps(r,sort_keys=True).encode()):r for r in rows}
    changed_lemmas={lemma for lemma,_,_,_ in came}
    dossier=[(i,c,review.source_key(headers[c['source_header_sha256']]))
             for i,c in enumerate(report['changed_definition_source_review']['anonymous_cases'])
             if 'source_header_sha256' in c and review.source_key(headers[c['source_header_sha256']]) in changed_lemmas]
    readers={};sixteen=Counter();restored=Counter();private=[];added_lemmas=Counter()
    try:
        for label,root in (('before',args.native),('after',target/'trial'),('baseline',args.baseline)):
            readers[label]=supines.direct.StrictRows(args.library,root)
        before_counts,covered_before=prefix.check_cells(readers['before'],cells)
        after_counts,covered_after=prefix.check_cells(readers['after'],cells)
        defective_before,_=prefix.check_cells(readers['before'],defective_cells)
        if covered_before-covered_after:raise ValueError('residual attachment repair loses a covered record')
        for form in forms+defective_forms:
            old=Counter(map(supines.direct.route,readers['before'].analyses(form,require_untruncated=True)))
            new=Counter(map(supines.direct.route,readers['after'].analyses(form,require_untruncated=True)))
            hist=Counter(map(supines.direct.route,readers['baseline'].analyses(form,require_untruncated=True)))
            sixteen['retained_rows']+=sum((old&new).values());sixteen['removed_rows']+=sum((old-new).values())
            sixteen['added_rows']+=sum((new-old).values());sixteen['changed_forms']+=bool(old-new or new-old)
            gained=new-old
            restored['historical_sixteen_field_readings_restored']+=sum(((hist-old)&gained).values())
            restored['additions_beyond_historical_baseline']+=sum((gained-(hist-old)).values())
            restored['forms_newly_recognized']+=bool(new and not old)
            restored['forms_no_longer_recognized']+=bool(old and not new)
            for key,count in gained.items():added_lemmas[key[1]]+=count
            private.append({'form':form.decode(),'before':sum(old.values()),'after':sum(new.values()),
                            'historical':sum(hist.values()),'restored':sum(((hist-old)&gained).values())})
        per_case=[{'case_position':i,'source_header_sha256':c['source_header_sha256'],
                   'historical_lost_readings':sum(c['readings'].values()),
                   'family_readings_added_under_lemma':added_lemmas.get(l,0)} for i,c,l in dossier]
        control=supines.direct.audit.audit(target/'forms',readers['after'],readers['after'],target/'control.jsonl',require_identical=True)
        delta=supines.direct.audit.audit(target/'forms',readers['before'],readers['after'],target/'delta.jsonl')
        global_report=None
        if args.forms is not None:
            global_control=supines.direct.audit.audit(args.forms,readers['after'],readers['after'],target/'global-control.jsonl',require_identical=True)
            global_delta=supines.direct.audit.audit(args.forms,readers['before'],readers['after'],target/'global-delta.jsonl')
            if (global_delta['counts']['distinct_forms']!=1033579
                    or changed.reproduction.candidate.original_rows_differ(args.baseline,global_delta['analysis_rows']['curated'],args.library)):
                raise ValueError('residual attachment global scope differs')
            # A LISTALL form may stop being recognized only when every reading it
            # had came from a repaired block's defective record: a perfect or
            # supine stem now withdrawn, or a conj3 present now conj2. Any other
            # lost form fails the qualification.
            lost=defective_only_losses(target/'global-delta.jsonl',{lemma for lemma,_,_,_ in gone},
                                       {lemma for lemma,_,kind,_ in gone if kind.startswith(b'conj')})
            global_report={'control':global_control,'comparison':global_delta,
                           'lost_forms_recognized_only_by_defective_readings':lost,
                           'removed_reading_displacement':prefix.displacement_review(target/'global-delta.jsonl',readers['after'])}
    finally:
        for reader in readers.values():reader.close()
    native.write_private(target/'family-evidence.jsonl',b''.join((json.dumps(r,sort_keys=True)+'\n').encode() for r in private))
    if any(native.digest(p)!=receipts[n] for n,p in paths.items()) or any(
            native.digest(args.native/'Latin/steminds'/n)!=indexes[n] or
            native.digest(args.baseline/'Latin/steminds'/n)!=baseline_indexes[n] for n in indexes):
        raise ValueError('residual attachment qualification changed an input')
    return {'schema':1,
            'scope':'four residual attachment families proven by the single source itype and the historical block output: vowel-anchored spectypes[] parts anchored outside the root, literal u^i perfects doubled on a stem in -u, class-less u^i and e^re headwords in -eo read as conj3, bare psus/ctus deponent supines appended after a final consonant; exact defective records replaced in a separate trial; family cells and optional LISTALL diagnostic; no production promotion',
            'native_scope':'engine-generated present, perfect and supine cells of each repaired record under its exact lemma, plus the cells of the removed defective records; historical restoration measured against the controlled rebuilt baseline on those forms only',
            'historical_defect':'truncstem() cuts from the last occurrence of a vowel found only in the preverb or nowhere; the literal u^i cases trim nothing on a stem already ending in u; the class-less u^i and e^re cases default to conj3 although the lemma stripping removed an -eo ending; a bare suffix supine with its letter absent is appended after the final consonant',
            'recovery':recovery,'replaced_record_classes':classes,'input_sha256':receipts,
            'trial_source_sha256':native.digest(target/'after.stems'),
            'original_indexes_sha256':indexes,'trial_indexes_sha256':trial_indexes,
            'native_family_before':before_counts,'native_family_after':after_counts,
            'defective_stem_cells_before':defective_before,
            'records_without_covered_cell_after':len(came)-len(covered_after),
            'distinct_family_forms':len(forms),'distinct_defective_forms':len(defective_forms),
            'family_sixteen_field_multisets':dict(sixteen),'historical_restoration_on_family_forms':dict(restored),
            'changed_definition_loss_cases':per_case,'family_comparison':delta,'identical_root_control':control,
            'global_listall':global_report,'private_family_evidence_sha256':native.digest(target/'family-evidence.jsonl'),
            'original_inputs_unchanged':True}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('report','candidate','headers','tei','native','library','baseline','tools','output'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--forms',type=Path)
    previous=os.umask(0o077)
    try:result=prepare(p.parse_args())
    finally:os.umask(previous)
    print(json.dumps({'latin_residual_attachments':result},sort_keys=True))


if __name__=='__main__':main()
