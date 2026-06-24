"""
Reorder PDF Content Panel Streams to Match Tags logical reading order.
Version 4: Tracks BT/ET text object boundaries using both initial and final segment states.
Only unmatched q/Q are filtered; BT/ET boundaries are preserved and closed correctly.
"""
import pikepdf
import copy
import re
import os
import shutil

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\City of Cape Coral Quarterly Investment Statement June 2024.pdf"
backup_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\City of Cape Coral Quarterly Investment Statement June 2024_backup.pdf"

def multiply_matrices(m1, m2):
    a1, b1, c1, d1, e1, f1 = m1
    a2, b2, c2, d2, e2, f2 = m2
    a = a1*a2 + c1*b2
    c = a1*c2 + c1*d2
    e = a1*e2 + c1*f2 + e1
    b = b1*a2 + d1*b2
    d = b1*c2 + d1*d2
    f = b1*e2 + d1*f2 + f1
    return [a, b, c, d, e, f]

class GraphicsStateTracker:
    def __init__(self):
        self.state = {
            'CTM': [1.0, 0.0, 0.0, 1.0, 0.0, 0.0],
            'stroke_color': None,
            'stroke_op': None,
            'fill_color': None,
            'fill_op': None,
            'stroke_cs': None,
            'fill_cs': None,
            'line_width': None,
            'line_cap': None,
            'line_join': None,
            'miter_limit': None,
            'dash_pattern': None,
            'font': None,
            'gs': None,
            'Tc': None,
            'Tw': None,
            'Tz': None,
            'TL': None,
            'Tr': None,
            'Ts': None,
            'is_text_object_active': False,
            'Tm': [1.0, 0.0, 0.0, 1.0, 0.0, 0.0],
            'Tlm': [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
        }
        self.stack = []
        
    def save(self):
        self.stack.append(self.copy_state(self.state))
        
    def restore(self):
        if self.stack:
            self.state = self.stack.pop()
            
    def copy_state(self, state):
        return {
            'CTM': list(state['CTM']),
            'stroke_color': list(state['stroke_color']) if state['stroke_color'] is not None else None,
            'stroke_op': state['stroke_op'],
            'fill_color': list(state['fill_color']) if state['fill_color'] is not None else None,
            'fill_op': state['fill_op'],
            'stroke_cs': state['stroke_cs'],
            'fill_cs': state['fill_cs'],
            'line_width': state['line_width'],
            'line_cap': state['line_cap'],
            'line_join': state['line_join'],
            'miter_limit': state['miter_limit'],
            'dash_pattern': list(state['dash_pattern']) if state['dash_pattern'] is not None else None,
            'font': list(state['font']) if state['font'] is not None else None,
            'gs': state['gs'],
            'Tc': state['Tc'],
            'Tw': state['Tw'],
            'Tz': state['Tz'],
            'TL': state['TL'],
            'Tr': state['Tr'],
            'Ts': state['Ts'],
            'is_text_object_active': state['is_text_object_active'],
            'Tm': list(state['Tm']),
            'Tlm': list(state['Tlm'])
        }
            
    def apply_instruction(self, inst):
        op = str(inst.operator)
        if op == 'q':
            self.save()
        elif op == 'Q':
            self.restore()
        elif op == 'cm':
            m = [float(x) for x in inst.operands]
            self.state['CTM'] = multiply_matrices(self.state['CTM'], m)
        elif op in ['rg', 'g', 'k', 'scn', 'sc']:
            self.state['fill_color'] = list(inst.operands)
            self.state['fill_op'] = op
        elif op in ['RG', 'G', 'K', 'SCN', 'SC']:
            self.state['stroke_color'] = list(inst.operands)
            self.state['stroke_op'] = op
        elif op == 'CS':
            self.state['stroke_cs'] = inst.operands[0]
        elif op == 'cs':
            self.state['fill_cs'] = inst.operands[0]
        elif op == 'w':
            self.state['line_width'] = float(inst.operands[0])
        elif op == 'J':
            self.state['line_cap'] = int(inst.operands[0])
        elif op == 'j':
            self.state['line_join'] = int(inst.operands[0])
        elif op == 'M':
            self.state['miter_limit'] = float(inst.operands[0])
        elif op == 'd':
            self.state['dash_pattern'] = list(inst.operands)
        elif op == 'Tf':
            self.state['font'] = list(inst.operands)
        elif op == 'gs':
            self.state['gs'] = inst.operands[0]
        elif op == 'Tc':
            self.state['Tc'] = float(inst.operands[0])
        elif op == 'Tw':
            self.state['Tw'] = float(inst.operands[0])
        elif op == 'Tz':
            self.state['Tz'] = float(inst.operands[0])
        elif op == 'TL':
            self.state['TL'] = float(inst.operands[0])
        elif op == 'Tr':
            self.state['Tr'] = int(inst.operands[0])
        elif op == 'Ts':
            self.state['Ts'] = float(inst.operands[0])
        elif op == 'BT':
            self.state['is_text_object_active'] = True
            self.state['Tm'] = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
            self.state['Tlm'] = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
        elif op == 'ET':
            self.state['is_text_object_active'] = False
        elif op == 'Tm':
            self.state['Tm'] = [float(x) for x in inst.operands]
            self.state['Tlm'] = list(self.state['Tm'])
        elif op == 'Td':
            tx, ty = float(inst.operands[0]), float(inst.operands[1])
            self.state['Tlm'] = multiply_matrices(self.state['Tlm'], [1.0, 0.0, 0.0, 1.0, tx, ty])
            self.state['Tm'] = list(self.state['Tlm'])
        elif op == 'TD':
            tx, ty = float(inst.operands[0]), float(inst.operands[1])
            self.state['TL'] = -ty
            self.state['Tlm'] = multiply_matrices(self.state['Tlm'], [1.0, 0.0, 0.0, 1.0, tx, ty])
            self.state['Tm'] = list(self.state['Tlm'])
        elif op == 'T*':
            ty = -self.state['TL'] if self.state['TL'] is not None else 0.0
            self.state['Tlm'] = multiply_matrices(self.state['Tlm'], [1.0, 0.0, 0.0, 1.0, 0.0, ty])
            self.state['Tm'] = list(self.state['Tlm'])

def segment_instructions(instructions):
    segments = []
    current_segment = []
    depth = 0
    
    for inst in instructions:
        op = str(inst.operator)
        if op in ['BDC', 'BMC']:
            if depth == 0:
                if current_segment:
                    segments.append({'type': 'unmarked', 'instructions': current_segment})
                    current_segment = []
            depth += 1
            current_segment.append(inst)
        elif op == 'EMC':
            depth -= 1
            current_segment.append(inst)
            if depth == 0:
                mcids = []
                for s_inst in current_segment:
                    s_op = str(s_inst.operator)
                    if s_op in ['BDC', 'BMC']:
                        if len(s_inst.operands) > 1 and isinstance(s_inst.operands[1], pikepdf.Dictionary):
                            prop = s_inst.operands[1]
                            if '/MCID' in prop:
                                mcids.append(int(prop['/MCID']))
                outer_tag = str(current_segment[0].operands[0])
                seg_type = 'marked' if mcids else 'artifact'
                segments.append({
                    'type': seg_type,
                    'tag': outer_tag,
                    'mcids': mcids,
                    'instructions': current_segment
                })
                current_segment = []
        else:
            current_segment.append(inst)
            
    if current_segment:
        segments.append({'type': 'unmarked', 'instructions': current_segment})
    return segments

def traverse_struct_tree_for_page(elem, target_page_ref, active_page_ref, collected):
    if not hasattr(elem, 'keys'): return
    pg = elem.get('/Pg')
    if pg is not None:
        current_active = pg
    else:
        current_active = active_page_ref
    k = elem.get('/K')
    if k is not None:
        if isinstance(k, (pikepdf.Integer, int)):
            if current_active and current_active.objgen == target_page_ref.objgen:
                collected.append(int(k))
        elif isinstance(k, pikepdf.Array):
            for child in k:
                if isinstance(child, (pikepdf.Integer, int)):
                    if current_active and current_active.objgen == target_page_ref.objgen:
                        collected.append(int(child))
                else:
                    traverse_struct_tree_for_page(child, target_page_ref, current_active, collected)
        elif isinstance(k, pikepdf.Dictionary):
            traverse_struct_tree_for_page(k, target_page_ref, current_active, collected)

def get_unmatched_q_Q_sets(instructions):
    stack = []
    unmatched_q = set()
    unmatched_Q = set()
    for idx, inst in enumerate(instructions):
        op = str(inst.operator)
        if op == 'q':
            stack.append(inst)
        elif op == 'Q':
            if stack:
                stack.pop()
            else:
                unmatched_Q.add(inst)
    for inst in stack:
        unmatched_q.add(inst)
    return unmatched_q, unmatched_Q

def reconstruct_segment_instructions(seg, cache):
    ops_list = []
    if seg['type'] in ['marked', 'artifact']:
        ops_list.append(seg['instructions'][0])
        
    # Every segment is wrapped in q ... Q to keep them isolated
    ops_list.append(pikepdf.ContentStreamInstruction([], cache['q']))
    
    state = seg['initial_state']
    
    # Restore CTM
    ops_list.append(pikepdf.ContentStreamInstruction(state['CTM'], cache['cm']))
    
    # Restore color spaces first
    if state['stroke_cs'] is not None:
        cs_name = pikepdf.Name(state['stroke_cs']) if isinstance(state['stroke_cs'], str) else state['stroke_cs']
        ops_list.append(pikepdf.ContentStreamInstruction([cs_name], cache['CS']))
    if state['fill_cs'] is not None:
        cs_name = pikepdf.Name(state['fill_cs']) if isinstance(state['fill_cs'], str) else state['fill_cs']
        ops_list.append(pikepdf.ContentStreamInstruction([cs_name], cache['cs']))
        
    # Restore colors
    if state['fill_color'] is not None and state['fill_op'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction(state['fill_color'], cache[state['fill_op']]))
    if state['stroke_color'] is not None and state['stroke_op'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction(state['stroke_color'], cache[state['stroke_op']]))
        
    # Restore graphics state dictionary
    if state['gs'] is not None:
        gs_name = pikepdf.Name(state['gs']) if isinstance(state['gs'], str) else state['gs']
        ops_list.append(pikepdf.ContentStreamInstruction([gs_name], cache['gs']))
        
    # Restore basic graphics state parameters
    if state['line_width'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction([state['line_width']], cache['w']))
    if state['line_cap'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction([state['line_cap']], cache['J']))
    if state['line_join'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction([state['line_join']], cache['j']))
    if state['miter_limit'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction([state['miter_limit']], cache['M']))
    if state['dash_pattern'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction(state['dash_pattern'], cache['d']))
        
    # Restore text state
    if state['font'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction(state['font'], cache['Tf']))
    if state['Tc'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction([state['Tc']], cache['Tc']))
    if state['Tw'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction([state['Tw']], cache['Tw']))
    if state['Tz'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction([state['Tz']], cache['Tz']))
    if state['TL'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction([state['TL']], cache['TL']))
    if state['Tr'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction([state['Tr']], cache['Tr']))
    if state['Ts'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction([state['Ts']], cache['Ts']))
        
    # Handle text object wrapping
    if state['is_text_object_active']:
        ops_list.append(pikepdf.ContentStreamInstruction([], cache['BT']))
        ops_list.append(pikepdf.ContentStreamInstruction(state['Tm'], cache['Tm']))
        
    ops_list.extend(seg['inner_instructions'])
    
    if seg['final_state']['is_text_object_active']:
        ops_list.append(pikepdf.ContentStreamInstruction([], cache['ET']))
        
    ops_list.append(pikepdf.ContentStreamInstruction([], cache['Q']))
    
    if seg['type'] in ['marked', 'artifact']:
        ops_list.append(seg['instructions'][-1])
        
    return ops_list

if __name__ == '__main__':
    # Create backup first
    if os.path.exists(pdf_path) and not os.path.exists(backup_path):
        print(f"Creating backup of original PDF to: {backup_path}")
        shutil.copy2(pdf_path, backup_path)

    print("Opening PDF file...")
    with pikepdf.open(pdf_path, allow_overwriting_input=True) as pdf:
        struct_root = pdf.Root['/StructTreeRoot']
        doc_k = struct_root['/K']
        
        # Pre-cache operators using a temporary stream
        print("Pre-caching operators...")
        all_ops_stream = pdf.make_stream(
            b'q Q cm rg g k scn sc RG G K SCN SC w Tf gs BMC BDC EMC J j M d Tc Tw Tz TL Tr Ts CS cs BT ET Tm Td TD T*'
        )
        cache = {str(inst.operator): inst.operator for inst in pikepdf.parse_content_stream(all_ops_stream)}
        
        pages_reordered = 0
        pages_skipped = 0
        
        for pi, page in enumerate(pdf.pages):
            # 1. Tags MCID order
            tags_order = []
            if isinstance(doc_k, pikepdf.Array):
                for item in doc_k:
                    traverse_struct_tree_for_page(item, page, None, tags_order)
            else:
                traverse_struct_tree_for_page(doc_k, page, None, tags_order)
                
            if not tags_order:
                print(f"Page {pi+1}: No tagged MCIDs. Skipping.")
                pages_skipped += 1
                continue
                
            # 2. Parse original content stream
            instructions = pikepdf.parse_content_stream(page)
            segments = segment_instructions(instructions)
            
            # Determine if we have marked segments
            marked_segments = [s for s in segments if s['type'] == 'marked']
            if not marked_segments:
                print(f"Page {pi+1}: No marked segments in stream. Skipping.")
                pages_skipped += 1
                continue
                
            # 3. Track state and filter unmatched operators (only unmatched q, Q)
            tracker = GraphicsStateTracker()
            for idx, seg in enumerate(segments):
                unmatched_q, unmatched_Q = get_unmatched_q_Q_sets(seg['instructions'])
                filter_set = unmatched_q | unmatched_Q
                
                state_captured = False
                for inst in seg['instructions']:
                    op = str(inst.operator)
                    if not state_captured and op not in ['BDC', 'BMC', 'EMC'] and inst not in filter_set:
                        seg['initial_state'] = tracker.copy_state(tracker.state)
                        state_captured = True
                    tracker.apply_instruction(inst)
                    
                if not state_captured:
                    seg['initial_state'] = tracker.copy_state(tracker.state)
                    
                # Capture final state
                seg['final_state'] = tracker.copy_state(tracker.state)
                
                if seg['type'] in ['marked', 'artifact']:
                    seg['inner_instructions'] = [inst for inst in seg['instructions'][1:-1] if inst not in filter_set]
                else:
                    seg['inner_instructions'] = [inst for inst in seg['instructions'] if inst not in filter_set]
                    
            # 4. Reorder marked segments based on tags_order rank
            mcid_rank = {mcid: idx for idx, mcid in enumerate(tags_order)}
            
            def get_segment_rank(seg):
                ranks = [mcid_rank[m] for m in seg['mcids'] if m in mcid_rank]
                return min(ranks) if ranks else 999999
                
            reordered_marked = sorted(marked_segments, key=get_segment_rank)
            
            # 5. Place reordered marked segments back into slots
            new_segments = []
            marked_iter = iter(reordered_marked)
            for seg in segments:
                if seg['type'] == 'marked':
                    try:
                        new_segments.append(next(marked_iter))
                    except StopIteration:
                        pass
                else:
                    new_segments.append(seg)
                    
            # 6. Reconstruct instructions
            new_instructions = []
            for seg in new_segments:
                new_instructions.extend(reconstruct_segment_instructions(seg, cache))
                
            # 7. Write back
            unparsed = pikepdf.unparse_content_stream(new_instructions)
            page['/Contents'] = pdf.make_stream(unparsed)
            
            print(f"Page {pi+1}: Reordered {len(marked_segments)} marked segments successfully.")
            pages_reordered += 1
            
        print(f"\nReordering complete. Reordered: {pages_reordered} pages, Skipped: {pages_skipped} pages.")
        
        # Save the PDF in-place
        print(f"Saving modified PDF to: {pdf_path}")
        pdf.save(pdf_path)
        print("PDF saved successfully!")
