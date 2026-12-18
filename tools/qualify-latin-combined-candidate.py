#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Qualify the combined Latin candidate natively; lexical evidence stays private."""
import argparse
from collections import Counter
import importlib.util
import json
import os
from pathlib import Path
import re

spec=importlib.util.spec_from_file_location('prefix',Path(__file__).with_name('qualify-latin-prefix-alternates.py'))
prefix=importlib.util.module_from_spec(spec);spec.loader.exec_module(prefix)
spec=importlib.util.spec_from_file_location('combine',Path(__file__).with_name('reconstruct-latin-combined-candidate.py'))
combine=importlib.util.module_from_spec(spec);spec.loader.exec_module(combine)
spec=importlib.util.spec_from_file_location('identity',Path(__file__).with_name('review-latin-removed-lemma-identity.py'))
identity=importlib.util.module_from_spec(spec);spec.loader.exec_module(identity)
spec=importlib.util.spec_from_file_location('residual',Path(__file__).with_name('qualify-latin-residual-attachments.py'))
residual=importlib.util.module_from_spec(spec);spec.loader.exec_module(residual)
primary=prefix.primary;changed=prefix.changed;review=prefix.review;native=prefix.native;supines=prefix.supines
COMBINED_SHA='ec3fc3d4b154db5ad0b9df0d7f337716f7ceb7e94eea760857800fc5c74ed46e'
# The combination followed by the extensions: a second candidate, qualified
# apart, that leaves the combination and its receipts as they are. Each
# extension keeps the fingerprint it was qualified with; the last one is the
# extended candidate.
EXTENSION_SHA={
           'vowel-initial-parts': '02cbcf07ea17f2a92f09b03593fa8716940321531dd122e173fb964d198c6849',
           'residual-grammars': 'bcf4f7f4daea22576e4b294d0d788fe8a0df9a5a04e971e12f003b29564e3bc2',
           'cited-witness-records': '71d680e7e90f27878712bc7304988e865956fec8ebc10d4dd0e9bc679b690963'
}
EXTENDED_SHA=EXTENSION_SHA['cited-witness-records']
# The earlier combination of nine stages, qualified on 1d91bb1.
PREVIOUS_COMBINED_SHA='d02f4bdb4a3a10c56ae25779cb5c4dd65d8f027d359d4d040daec05ce88944f0'
STAGE_SHA={
           'editor-attributions': '46e06edb3f4401c1ce0f921f53c11d602ff0fa44a8222e982e13d33dec992dde',
           'itype-tag-leak': 'd7bfa6ee9ee56252d62c82b31875cb9ec844ac8f0e0e8333751211fd6c142487',
           'velar-short-suffix': 'c99b856d4d02c99fe71be3ce3bb63f9f46d03dedd8b482eac9f448ea7209c3fd',
           'anchor-duplication': '78ed905dbdf5c2b91c35a2d7b5309d45b851000be1ea969368d533be29b92ba0',
           'sigmatic-suffix': '218470eb2bd0cef56fcd6f5e7ee0dcc08fac1a1e18320cfc03acd07aa81ef9c5',
           'residual-attachments': '991364c4267f36ef8d8643eb7f80d2bed73f9b7ff62b9db4076e7afdce5ddf43',
           'joined-itypes': 'd23878fd04cc557c941bb6d7d916a68371a2464ee1d42c38d8c73b7ec4c95cec',
           'jicio-parts': 'd23878fd04cc557c941bb6d7d916a68371a2464ee1d42c38d8c73b7ec4c95cec',
           'prefix-alternates': '4db98c54d522524e7b239185be5294c8f5f752fefd50dd54fb54a0dc323fe8da',
           'backlinked-presents': '4d2dea2627091bdfe6b8d22d96695ce4e48454025aee71e2266be52093174216',
           'quoted-presents': 'ec3fc3d4b154db5ad0b9df0d7f337716f7ceb7e94eea760857800fc5c74ed46e'
}


def record_delta(before,after):
    old=review.probe.definitions(before);new=review.probe.definitions(after)
    parse=lambda counter:[(lemma,line.split()[0][4:],line.split()[1],tuple(line.split()[2:]))
                          for (lemma,line),count in sorted(counter.items()) for _ in range(count)]
    return parse(Counter(old-new)),parse(Counter(new-old))


def text_readings(reader):
    """The candidate's eleven-field readings of a form, as text tuples for the lemma-identity review."""
    def readings(form):
        return [tuple(v.decode() if isinstance(v,bytes) else v for v in supines.direct.loss.signature(r))
                for r in reader.analyses(form.encode('ascii'),require_untruncated=True)]
    return readings


def classify_removed(gone):
    classes=Counter()
    for lemma,stem,kind,flags in gone:
        if re.search(rb'[A-Z]',stem):classes['attribution_stem']+=1
        elif stem.endswith(b'/ityp'):classes['leaked_tag_stem']+=1
        elif kind==b'conj1' and not flags:classes['reclassed_conj1_present']+=1
        else:classes['replaced_'+kind.decode()]+=1
    return dict(classes)


def extension_cells(came,before,after):
    """Family cells of the records an extension adds, read before and after it."""
    cells,classes=prefix.family_cells(came)
    before_counts,covered_before=prefix.check_cells(before,cells)
    after_counts,covered_after=prefix.check_cells(after,cells)
    if covered_before-covered_after:raise ValueError('extended candidate loses a covered added record')
    return {'added_record_classes':classes,'added_records':len(came),'removed_records':0,
            'created_lemmas':len({lemma for lemma,_,_,_ in came}),
            'native_family_before':before_counts,'native_family_after':after_counts,
            'records_without_covered_cell_after':len({(l,s,k) for _,_,l,s,k in cells})-len(covered_after),
            'unsupported_added_records':sum(n for c,n in classes.items() if c.startswith('unsupported_')),'global_listall':None}


def extension(args,target,stems,readers,lost_forms):
    """Qualify the extended candidate against the combination, which stays the reference.

    The extensions create blocks; they must remove no record, lose no covered
    cell and, over LISTALL, leave no form the combination recognizes
    unrecognized. A reading may still move: a new direct analysis displaces
    an enclitic retry, which the displacement review counts. The last
    extension is also measured alone, against the extended candidate
    qualified before it, under the same three conditions."""
    report=combine.extend(stems,args.headers,args.tei,args.filters,target/'extension',
                          {'library':args.library,'baseline':args.baseline,'tools':args.tools})
    if [(s['stage'],s['output_sha256']) for s in report['stages']]!=list(EXTENSION_SHA.items()) or report['output_sha256']!=EXTENDED_SHA:
        raise ValueError('extended candidate differs from the qualified one')
    extended=target/'extension/extended.stems'
    gone,came=record_delta(stems.read_bytes(),extended.read_bytes())
    if gone:raise ValueError('extension removes a record of the combination')
    trial_indexes=native.build_trial(args.baseline,extended,args.tools,target/'extension-trial')
    reader=supines.direct.StrictRows(args.library,target/'extension-trial')
    audit=supines.direct.audit.audit;keys=('counts','analysis_rows','global_eleven_field_multisets','changed_analysis_counts')
    previous_reader=None
    try:
        result={'scope':'extension, not repair: the combined candidate followed by blocks the historical filters never emitted; family cells of every created record and, with LISTALL, comparison against the combination and against the controlled rebuilt baseline; the last extension also measured alone against the extended candidate qualified before it; the combination stays the reference',
                'extension':report,'extended_source_sha256':native.digest(extended),'trial_indexes_sha256':trial_indexes,
                **extension_cells(came,readers['after'],reader),'last_extension':None}
        if args.forms is not None:
            delta=audit(args.forms,readers['after'],reader,target/'extension-delta.jsonl')
            if delta['counts'].get('recognized_curated__absent_rebuilt'):
                raise ValueError('extended candidate loses a form the combination recognizes')
            baseline_extended=audit(args.forms,readers['baseline'],reader,target/'baseline-extended.jsonl')
            result['global_listall']={'combination_to_extended':{k:delta[k] for k in keys},
                'removed_reading_displacement':prefix.displacement_review(target/'extension-delta.jsonl',reader),
                'controlled_baseline_to_extended':{k:baseline_extended[k] for k in keys+('lost_forms_diagnostic',)},
                'completely_lost_forms_no_longer_lost':lost_forms-baseline_extended['lost_forms_diagnostic']['forms']}
        if len(report['stages'])>1:
            last=report['stages'][-1];previous=target/'extension'/report['stages'][-2]['stage']/'after.stems'
            if native.digest(previous)!=last['input_sha256']:
                raise ValueError('last extension was not applied to the extended candidate qualified before it')
            gone,came=record_delta(previous.read_bytes(),extended.read_bytes())
            if gone:raise ValueError('last extension removes a record of the candidate before it')
            previous_indexes=native.build_trial(args.baseline,previous,args.tools,target/'previous-extension-trial')
            previous_reader=supines.direct.StrictRows(args.library,target/'previous-extension-trial')
            alone={'stage':last['stage'],'previous_source_sha256':last['input_sha256'],
                   'previous_trial_indexes_sha256':previous_indexes,**extension_cells(came,previous_reader,reader)}
            if args.forms is not None:
                delta=audit(args.forms,previous_reader,reader,target/'last-extension-delta.jsonl')
                if delta['counts'].get('recognized_curated__absent_rebuilt'):
                    raise ValueError('last extension loses a form the candidate before it recognizes')
                baseline_previous=audit(args.forms,readers['baseline'],previous_reader,target/'baseline-previous-extension.jsonl')
                alone['global_listall']={'previous_to_extended':{k:delta[k] for k in keys},
                    'removed_reading_displacement':prefix.displacement_review(target/'last-extension-delta.jsonl',reader),
                    'controlled_baseline_to_previous':{k:baseline_previous[k] for k in keys+('lost_forms_diagnostic',)},
                    'completely_lost_forms_no_longer_lost':baseline_previous['lost_forms_diagnostic']['forms']-baseline_extended['lost_forms_diagnostic']['forms']}
            result['last_extension']=alone
    finally:
        reader.close()
        if previous_reader is not None:previous_reader.close()
    return result


def prepare(args):
    paths={n:getattr(args,n) for n in ('report','candidate','headers','tei')}
    receipts={'report':primary.REPORT_SHA,'candidate':changed.reproduction.candidate.CANDIDATE_SHA,
              'headers':review.RECEIPTS['headers'],'tei':review.RECEIPTS['tei']}
    if args.forms is not None:paths['forms']=args.forms;receipts['forms']=prefix.FORMS_SHA
    if any(native.digest(p)!=receipts[n] for n,p in paths.items()):
        raise ValueError('combined candidate input receipt differs')
    report=json.loads(args.report.read_bytes())
    if report['changed_definition_source_review']['changed_definition_lemmas']!=59:
        raise ValueError('combined candidate report scope differs')
    target=changed.loss.private_target(args.output,[*paths.values(),args.native,args.library,args.baseline,args.tools,args.filters])
    target.mkdir(mode=0o700)
    baseline_indexes={n:native.digest(args.baseline/'Latin/steminds'/n) for n in changed.reproduction.candidate.INDEXES}
    indexes={n:native.digest(args.native/'Latin/steminds'/n) for n in baseline_indexes}
    if indexes!=changed.reproduction.candidate.INDEXES:
        raise ValueError('combined candidate original native receipt differs')
    combination=combine.prepare(args.candidate,args.headers,args.tei,args.filters,target/'combination')
    if combination['output_sha256']!=COMBINED_SHA or any(
            s['output_sha256']!=STAGE_SHA[s['stage']] for s in combination['stages']):
        raise ValueError('combined candidate stages differ from the qualified sequence')
    stems=target/'combination/combined.stems'
    before=args.candidate.read_bytes();after=stems.read_bytes()
    gone,came=record_delta(before,after)
    trial_indexes=native.build_trial(args.baseline,stems,args.tools,target/'trial')
    if any(trial_indexes[n]!=indexes[n] for n in ('nomind','nomind.lindex')):
        raise ValueError('combined candidate changes nominal indexes')
    cells,classes=prefix.family_cells(came)
    forms=sorted({c[0] for c in cells})
    native.write_private(target/'forms',b''.join(f+b'\n' for f in forms))
    first=review.sibling('repair-latin-first-conjugation')
    rows,_,_=first.source_rows(args.headers,args.tei)
    headers={review.probe.digest(json.dumps(r,sort_keys=True).encode()):r for r in rows}
    changed_lemmas={lemma for lemma,_,_,_ in came}|{lemma for lemma,_,_,_ in gone}
    dossier=[(i,c,review.source_key(headers[c['source_header_sha256']]))
             for i,c in enumerate(report['changed_definition_source_review']['anonymous_cases'])
             if 'source_header_sha256' in c and review.source_key(headers[c['source_header_sha256']]) in changed_lemmas]
    readers={};sixteen=Counter();restored=Counter();private=[];added_lemmas=Counter()
    try:
        for label,root in (('before',args.native),('after',target/'trial'),('baseline',args.baseline)):
            readers[label]=supines.direct.StrictRows(args.library,root)
        before_counts,covered_before=prefix.check_cells(readers['before'],cells)
        after_counts,covered_after=prefix.check_cells(readers['after'],cells)
        if covered_before-covered_after:raise ValueError('combined candidate loses a covered added record')
        for form in forms:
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
                raise ValueError('combined candidate global scope differs')
            # The attachment repairs withdraw defective perfect and supine stems
            # and reclass a few presents; a LISTALL form may stop being recognized
            # only when every reading it had came from one of those records (see
            # the sigmatic and residual qualifications). Any other lost form fails
            # the qualification.
            defective_lemmas={lemma for lemma,_,kind,_ in gone if kind in (b'perfstem',b'pp4')}
            reclassed_lemmas={lemma for lemma,_,kind,_ in gone if kind.startswith(b'conj')}
            lost=residual.defective_only_losses(target/'global-delta.jsonl',defective_lemmas|reclassed_lemmas,reclassed_lemmas)
            displacement=prefix.displacement_review(target/'global-delta.jsonl',readers['after'])
            # The controlled rebuilt baseline against the original and the combined
            # candidate: readings the combination restores are those removed by the
            # original candidate and no longer removed by the combined one.
            baseline_original=supines.direct.audit.audit(args.forms,readers['baseline'],readers['before'],target/'baseline-original.jsonl')
            baseline_combined=supines.direct.audit.audit(args.forms,readers['baseline'],readers['after'],target/'baseline-combined.jsonl')
            # Readings the combination still removes that the candidate carries under
            # another lemma: the lemma-identity share of the remaining backlog, on the
            # original candidate for reference and on the combined one.
            lemma_identity={'original':identity.review(target/'baseline-original.jsonl',text_readings(readers['before']),target/'identity-original.jsonl'),
                            'combined':identity.review(target/'baseline-combined.jsonl',text_readings(readers['after']),target/'identity-combined.jsonl')}
            global_report={'control':global_control,'comparison':global_delta,'removed_reading_displacement':displacement,
                           'original_candidate_rows':changed.reproduction.candidate.original_rows(args.baseline,global_delta['analysis_rows']['curated'],args.library),
                           'lost_forms_recognized_only_by_defective_readings':lost,
                           'removed_reading_lemma_identity':lemma_identity,
                           'controlled_baseline_to_original':{k:baseline_original[k] for k in ('counts','analysis_rows','global_eleven_field_multisets','changed_analysis_counts','lost_forms_diagnostic')},
                           'controlled_baseline_to_combined':{k:baseline_combined[k] for k in ('counts','analysis_rows','global_eleven_field_multisets','changed_analysis_counts','lost_forms_diagnostic')},
                           'historical_readings_no_longer_removed':baseline_original['global_eleven_field_multisets']['removed_rows']-baseline_combined['global_eleven_field_multisets']['removed_rows'],
                           'completely_lost_forms_no_longer_lost':baseline_original['lost_forms_diagnostic']['forms']-baseline_combined['lost_forms_diagnostic']['forms']}
        extended=extension(args,target,stems,readers,
                           baseline_combined['lost_forms_diagnostic']['forms'] if args.forms is not None else None)
    finally:
        for reader in readers.values():reader.close()
    native.write_private(target/'family-evidence.jsonl',b''.join((json.dumps(r,sort_keys=True)+'\n').encode() for r in private))
    if any(native.digest(p)!=receipts[n] for n,p in paths.items()) or any(
            native.digest(args.native/'Latin/steminds'/n)!=indexes[n] or
            native.digest(args.baseline/'Latin/steminds'/n)!=baseline_indexes[n] for n in indexes):
        raise ValueError('combined candidate qualification changed an input')
    return {'schema':1,
            'scope':'the nine separately qualified trials, the joined-itype extension of the attachment repairs and the earlier -jicio repair combined in sequence on one private candidate; family cells of every added record, LISTALL comparison against the original candidate and against the controlled rebuilt baseline, with the lemma-identity review of the readings still removed; no production promotion',
            'native_scope':'engine-generated cells of each added record under its exact lemma and class; historical restoration on those forms and, with LISTALL, globally against the controlled rebuilt baseline; no independent form attestation',
            'combination':combination,'added_record_classes':classes,'removed_record_classes':classify_removed(gone),
            'added_records':len(came),'removed_records':len(gone),'input_sha256':receipts,
            'combined_source_sha256':native.digest(stems),
            'original_indexes_sha256':indexes,'trial_indexes_sha256':trial_indexes,
            'native_family_before':before_counts,'native_family_after':after_counts,
            'records_without_covered_cell_after':len(came)-len(covered_after),
            'distinct_family_forms':len(forms),'family_sixteen_field_multisets':dict(sixteen),
            'historical_restoration_on_family_forms':dict(restored),
            'changed_definition_loss_cases':per_case,'family_comparison':delta,'identical_root_control':control,
            'global_listall':global_report,'extension':extended,'private_family_evidence_sha256':native.digest(target/'family-evidence.jsonl'),
            'original_inputs_unchanged':True}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('report','candidate','headers','tei','native','library','baseline','tools','filters','output'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--forms',type=Path)
    args=p.parse_args()
    previous=os.umask(0o077)
    try:result=prepare(args)
    finally:os.umask(previous)
    print(json.dumps({'latin_combined_candidate':result},sort_keys=True))


if __name__=='__main__':main()
