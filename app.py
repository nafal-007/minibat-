import os
import shutil
import pikepdf
import fitz
from PIL import Image, ImageChops
from flask import Flask, request, jsonify, send_file, render_template
import uuid
import re


app = Flask(__name__)
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Helper functions from our reordering script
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
                if outer_tag == '/Artifact':
                    seg_type = 'artifact'
                else:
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

def reconstruct_segment_instructions(seg, cache):
    ops_list = []
    if seg['type'] in ['marked', 'artifact']:
        ops_list.append(seg['instructions'][0])
        
    ops_list.append(pikepdf.ContentStreamInstruction([], cache['q']))
    state = seg['initial_state']
    
    ops_list.append(pikepdf.ContentStreamInstruction(state['CTM'], cache['cm']))
    if state['stroke_cs'] is not None:
        cs_name = pikepdf.Name(state['stroke_cs']) if isinstance(state['stroke_cs'], str) else state['stroke_cs']
        ops_list.append(pikepdf.ContentStreamInstruction([cs_name], cache['CS']))
    if state['fill_cs'] is not None:
        cs_name = pikepdf.Name(state['fill_cs']) if isinstance(state['fill_cs'], str) else state['fill_cs']
        ops_list.append(pikepdf.ContentStreamInstruction([cs_name], cache['cs']))
        
    if state['fill_color'] is not None and state['fill_op'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction(state['fill_color'], cache[state['fill_op']]))
    if state['stroke_color'] is not None and state['stroke_op'] is not None:
        ops_list.append(pikepdf.ContentStreamInstruction(state['stroke_color'], cache[state['stroke_op']]))
        
    if state['gs'] is not None:
        gs_name = pikepdf.Name(state['gs']) if isinstance(state['gs'], str) else state['gs']
        ops_list.append(pikepdf.ContentStreamInstruction([gs_name], cache['gs']))
        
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

# Extract global tags structure recursively mapping to page numbers
def traverse_global_struct_tree(elem, parent_page_num, page_obj_to_num):
    if not hasattr(elem, 'keys'):
        return None
        
    pg = elem.get('/Pg')
    if pg is not None:
        page_num = page_obj_to_num.get(pg.objgen, parent_page_num)
    else:
        page_num = parent_page_num
        
    role = str(elem.get('/S', '/Unknown'))
    title = str(elem.get('/T', ''))
    
    node = {
        'role': role,
        'title': title,
        'page': page_num,
        'children': []
    }
    
    k = elem.get('/K')
    if k is not None:
        if isinstance(k, (pikepdf.Integer, int)):
            node['children'].append({
                'type': 'MCID',
                'mcid': int(k),
                'page': page_num
            })
        elif isinstance(k, pikepdf.Array):
            for child in k:
                if isinstance(child, (pikepdf.Integer, int)):
                    node['children'].append({
                        'type': 'MCID',
                        'mcid': int(child),
                        'page': page_num
                    })
                else:
                    child_res = traverse_global_struct_tree(child, page_num, page_obj_to_num)
                    if child_res:
                        node['children'].append(child_res)
        elif isinstance(k, pikepdf.Dictionary):
            child_res = traverse_global_struct_tree(k, page_num, page_obj_to_num)
            if child_res:
                node['children'].append(child_res)
                
    return node


def extract_text_from_instructions(instructions):
    text_parts = []
    for inst in instructions:
        op = str(inst.operator)
        if op == 'Tj':
            s = inst.operands[0]
            if isinstance(s, pikepdf.String):
                text_parts.append(str(s))
        elif op == 'TJ':
            for item in inst.operands[0]:
                if isinstance(item, pikepdf.String):
                    text_parts.append(str(item))
    raw = "".join(text_parts)
    # Clean control characters and limit length
    clean = re.sub(r'[\x00-\x1F\x7F-\x9F]', ' ', raw).strip()
    return clean[:80] + "..." if len(clean) > 80 else clean

def map_segments_to_bboxes(fitz_page, pik_page, segments, segments_list):
    try:
        words = fitz_page.get_text("words")
    except Exception:
        words = []
        
    try:
        page_h = float(fitz_page.rect.height)
    except Exception:
        page_h = 792.0
        
    try:
        crop_box = pik_page.get('/CropBox') or pik_page.get('/MediaBox')
        if crop_box:
            crop_x0 = float(crop_box[0])
            crop_y0 = float(crop_box[1])
            crop_x1 = float(crop_box[2])
            crop_y1 = float(crop_box[3])
            crop_h = crop_y1 - crop_y0
        else:
            crop_x0 = 0.0
            crop_y0 = 0.0
            crop_h = page_h
    except Exception:
        crop_x0 = 0.0
        crop_y0 = 0.0
        crop_h = page_h

    def transform_point(ctm, x, y):
        a, b, c, d, e, f = ctm
        tx = a * x + c * y + e
        ty = b * x + d * y + f
        return tx - crop_x0, (crop_y0 + crop_h) - ty

    tracker = GraphicsStateTracker()
    
    for idx, (seg, seg_dict) in enumerate(zip(segments, segments_list)):
        points = []
        
        for inst in seg['instructions']:
            op = str(inst.operator)
            
            if op in ['Tj', 'TJ', "'", '"']:
                ctm = tracker.state['CTM']
                tm = tracker.state['Tm']
                
                a1, b1, c1, d1, e1, f1 = ctm
                a2, b2, c2, d2, e2, f2 = tm
                tx = a1 * e2 + c1 * f2 + e1
                ty = b1 * e2 + d1 * f2 + f1
                points.append((tx - crop_x0, (crop_y0 + crop_h) - ty))
                
                font_size = 10.0
                if tracker.state['font'] is not None and len(tracker.state['font']) > 1:
                    try:
                        font_size = float(tracker.state['font'][1])
                    except ValueError:
                        pass
                
                char_count = 0
                spacing_adjustment = 0.0
                if op == 'Tj':
                    char_count = len(str(inst.operands[0]))
                elif op == 'TJ':
                    for item in inst.operands[0]:
                        if isinstance(item, pikepdf.String):
                            char_count += len(str(item))
                        elif isinstance(item, (int, float, pikepdf.Integer, pikepdf.Real)):
                            spacing_adjustment -= float(item) / 1000.0
                
                approx_width = (char_count + spacing_adjustment) * font_size * 0.6
                a_p = a1 * a2 + c1 * b2
                b_p = b1 * a2 + d1 * b2
                ex = tx + a_p * approx_width
                ey = ty + b_p * approx_width
                points.append((ex - crop_x0, (crop_y0 + crop_h) - ey))
                
                c_p = a1 * c2 + c1 * d2
                d_p = b1 * c2 + d1 * d2
                points.append(((tx + c_p * font_size) - crop_x0, (crop_y0 + crop_h) - (ty + d_p * font_size)))
                points.append(((ex + c_p * font_size) - crop_x0, (crop_y0 + crop_h) - (ey + d_p * font_size)))
                
            elif op == 're':
                try:
                    x, y, w, h = [float(val) for val in inst.operands]
                    ctm = tracker.state['CTM']
                    points.append(transform_point(ctm, x, y))
                    points.append(transform_point(ctm, x + w, y))
                    points.append(transform_point(ctm, x, y + h))
                    points.append(transform_point(ctm, x + w, y + h))
                except Exception:
                    pass
            elif op in ['m', 'l']:
                try:
                    x, y = [float(val) for val in inst.operands]
                    ctm = tracker.state['CTM']
                    points.append(transform_point(ctm, x, y))
                except Exception:
                    pass
            elif op in ['c', 'v', 'y']:
                try:
                    ctm = tracker.state['CTM']
                    for i in range(0, len(inst.operands), 2):
                        x = float(inst.operands[i])
                        y = float(inst.operands[i+1])
                        points.append(transform_point(ctm, x, y))
                except Exception:
                    pass
            elif op == 'Do':
                try:
                    ctm = tracker.state['CTM']
                    points.append(transform_point(ctm, 0, 0))
                    points.append(transform_point(ctm, 1, 0))
                    points.append(transform_point(ctm, 0, 1))
                    points.append(transform_point(ctm, 1, 1))
                except Exception:
                    pass
                
            tracker.apply_instruction(inst)
            
        if points:
            ax0 = min(p[0] for p in points)
            ay0 = min(p[1] for p in points)
            ax1 = max(p[0] for p in points)
            ay1 = max(p[1] for p in points)
            
            overlapping_words = []
            for w in words:
                wx0, wy0, wx1, wy1 = w[0], w[1], w[2], w[3]
                if (wy1 >= ay0 - 3 and wy0 <= ay1 + 3) and (wx1 >= ax0 - 5 and wx0 <= ax1 + 5):
                    overlapping_words.append(w)
            
            if overlapping_words:
                x0 = min(w[0] for w in overlapping_words)
                y0 = min(w[1] for w in overlapping_words)
                x1 = max(w[2] for w in overlapping_words)
                y1 = max(w[3] for w in overlapping_words)
                seg_dict['bbox'] = [x0, y0, x1, y1]
            else:
                seg_dict['bbox'] = [ax0, ay0, ax1, ay1]
        else:
            seg_dict['bbox'] = None

def parse_and_align_pdf(file_id, filename, file_path):
    with pikepdf.open(file_path) as pdf:
        has_tags = '/StructTreeRoot' in pdf.Root
        page_count = len(pdf.pages)
        
        global_tags_tree = None
        pages_info = []
        if has_tags:
            struct_root = pdf.Root['/StructTreeRoot']
            doc_k = struct_root.get('/K')
            
            page_obj_to_num = {}
            for idx, page in enumerate(pdf.pages):
                page_obj_to_num[page.objgen] = idx + 1
                
            if doc_k is not None:
                global_tags_tree_children = []
                if isinstance(doc_k, pikepdf.Array):
                    for item in doc_k:
                        res = traverse_global_struct_tree(item, None, page_obj_to_num)
                        if res: global_tags_tree_children.append(res)
                else:
                    res = traverse_global_struct_tree(doc_k, None, page_obj_to_num)
                    if res: global_tags_tree_children.append(res)
                global_tags_tree = {'role': 'Tags', 'children': global_tags_tree_children}
                
                # Recursively check if there are any actual tag nodes in the tree
                def count_elements(n):
                    if not n:
                        return 0
                    if n.get('type') == 'MCID':
                        return 1
                    c = 0
                    for child in n.get('children', []):
                        if child.get('type') == 'MCID' or child.get('role', '').replace('/', '') not in ['Document', 'Unknown']:
                            c += 1
                        c += count_elements(child)
                    return c
                
                if count_elements(global_tags_tree) == 0:
                    has_tags = False
                    global_tags_tree = None
            
            for pi, page in enumerate(pdf.pages):
                # Tags order
                tags_order = []
                if doc_k is not None:
                    if isinstance(doc_k, pikepdf.Array):
                        for item in doc_k:
                            traverse_struct_tree_for_page(item, page, None, tags_order)
                    else:
                        traverse_struct_tree_for_page(doc_k, page, None, tags_order)
                        
                # Parse original content stream segments
                instructions = pikepdf.parse_content_stream(page)
                segments = segment_instructions(instructions)
                
                segments_list = []
                for idx, seg in enumerate(segments):
                    text = extract_text_from_instructions(seg['instructions'])
                    segments_list.append({
                        'index': idx,
                        'type': seg['type'],
                        'tag': seg.get('tag', ''),
                        'mcids': seg.get('mcids', []),
                        'text': text
                    })
                
                # Align segments to bboxes
                doc_fitz = fitz.open(file_path)
                fitz_page = doc_fitz[pi]
                map_segments_to_bboxes(fitz_page, page, segments, segments_list)
                page_w = float(fitz_page.rect.width)
                page_h = float(fitz_page.rect.height)
                doc_fitz.close()
                    
                pages_info.append({
                    'page_num': pi + 1,
                    'tags_count': len(tags_order),
                    'tags_order': tags_order,
                    'segments': segments_list,
                    'page_width': page_w,
                    'page_height': page_h
                })
        else:
            doc_fitz = fitz.open(file_path)
            for pi in range(page_count):
                fitz_page = doc_fitz[pi]
                pages_info.append({
                    'page_num': pi + 1,
                    'tags_count': 0,
                    'tags_order': [],
                    'segments': [],
                    'page_width': float(fitz_page.rect.width),
                    'page_height': float(fitz_page.rect.height)
                })
            doc_fitz.close()
                
        return {
            'file_id': file_id,
            'filename': filename,
            'page_count': page_count,
            'has_tags': has_tags,
            'pages': pages_info,
            'global_tags_tree': global_tags_tree
        }

# Flask Web Server Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/upload', methods=['POST'])
def upload_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400
        
    file_id = str(uuid.uuid4())
    orig_path = os.path.join(UPLOAD_FOLDER, f"{file_id}_orig.pdf")
    file.save(orig_path)
    
    try:
        res_data = parse_and_align_pdf(file_id, file.filename, orig_path)
        return jsonify(res_data)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': f"Failed to parse PDF: {str(e)}"}), 500

@app.route('/api/preload')
def preload_pdf():
    filename = request.args.get('filename')
    if not filename:
        return jsonify({'error': 'Missing filename'}), 400
        
    # Restrict to current workspace folder for security
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(workspace_dir, filename)
    
    if not os.path.exists(source_path):
        return jsonify({'error': f"Preload file {filename} not found"}), 404
        
    file_id = str(uuid.uuid4())
    orig_path = os.path.join(UPLOAD_FOLDER, f"{file_id}_orig.pdf")
    shutil.copy2(source_path, orig_path)
    
    try:
        res_data = parse_and_align_pdf(file_id, filename, orig_path)
        return jsonify(res_data)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': f"Failed to preload PDF: {str(e)}"}), 500

@app.route('/api/arrange', methods=['POST'])
def arrange_pdf():
    data = request.json
    file_id = data.get('file_id')
    if not file_id:
        return jsonify({'error': 'Missing file_id'}), 400
        
    orig_path = os.path.join(UPLOAD_FOLDER, f"{file_id}_orig.pdf")
    arranged_path = os.path.join(UPLOAD_FOLDER, f"{file_id}_arranged.pdf")
    
    if not os.path.exists(orig_path):
        return jsonify({'error': 'Original file not found'}), 404
        
    try:
        shutil.copy2(orig_path, arranged_path)
        with pikepdf.open(arranged_path, allow_overwriting_input=True) as pdf:
            struct_root = pdf.Root.get('/StructTreeRoot')
            if struct_root is None:
                return jsonify({'error': 'PDF is not tagged (no /StructTreeRoot)'}), 400
            doc_k = struct_root.get('/K')
            
            # Pre-cache operators using a temporary stream
            all_ops_stream = pdf.make_stream(
                b'q Q cm rg g k scn sc RG G K SCN SC w Tf gs BMC BDC EMC J j M d Tc Tw Tz TL Tr Ts CS cs BT ET Tm Td TD T*'
            )
            cache = {str(inst.operator): inst.operator for inst in pikepdf.parse_content_stream(all_ops_stream)}
            
            for pi, page in enumerate(pdf.pages):
                tags_order = []
                if isinstance(doc_k, pikepdf.Array):
                    for item in doc_k:
                        traverse_struct_tree_for_page(item, page, None, tags_order)
                else:
                    traverse_struct_tree_for_page(doc_k, page, None, tags_order)
                    
                if not tags_order:
                    continue
                    
                instructions = pikepdf.parse_content_stream(page)
                segments = segment_instructions(instructions)
                
                marked_segments = [s for s in segments if s['type'] == 'marked']
                if not marked_segments:
                    continue
                    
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
                        
                    seg['final_state'] = tracker.copy_state(tracker.state)
                    
                    if seg['type'] in ['marked', 'artifact']:
                        seg['inner_instructions'] = [inst for inst in seg['instructions'][1:-1] if inst not in filter_set]
                    else:
                        seg['inner_instructions'] = [inst for inst in seg['instructions'] if inst not in filter_set]
                        
                mcid_rank = {mcid: idx for idx, mcid in enumerate(tags_order)}
                
                # Refined reordering rule: reorder only referenced text/image marked segments
                referenced_marked = []
                for s in segments:
                    if s['type'] == 'marked':
                        has_text = any(str(inst.operator) in ['Tj', 'TJ', "'", '"'] for inst in s['instructions'])
                        is_figure = s.get('tag') in ['/Figure', '/Form', '/XObject']
                        if any(m in mcid_rank for m in s['mcids']) and (has_text or is_figure):
                            referenced_marked.append(s)
                            
                def get_segment_rank(seg):
                    ranks = [mcid_rank[m] for m in seg['mcids'] if m in mcid_rank]
                    return min(ranks) if ranks else 999999
                    
                reordered_marked = sorted(referenced_marked, key=get_segment_rank)
                
                new_segments = []
                marked_iter = iter(reordered_marked)
                for seg in segments:
                    if seg['type'] == 'marked' and seg in referenced_marked:
                        try:
                            new_segments.append(next(marked_iter))
                        except StopIteration:
                            pass
                    else:
                        new_segments.append(seg)
                        
                new_instructions = []
                for seg in new_segments:
                    new_instructions.extend(reconstruct_segment_instructions(seg, cache))
                    
                unparsed = pikepdf.unparse_content_stream(new_instructions)
                page['/Contents'] = pdf.make_stream(unparsed)
                
            pdf.save(arranged_path)
            
            # Extract the new arranged segment sequence to return to client
            arranged_pages = []
            with pikepdf.open(arranged_path) as verify_pdf:
                doc_fitz = fitz.open(arranged_path)
                for pi, page in enumerate(verify_pdf.pages):
                    instructions = pikepdf.parse_content_stream(page)
                    segments = segment_instructions(instructions)
                    segments_list = []
                    for idx, seg in enumerate(segments):
                        text = extract_text_from_instructions(seg['instructions'])
                        segments_list.append({
                            'index': idx,
                            'type': seg['type'],
                            'tag': seg.get('tag', ''),
                            'mcids': seg.get('mcids', []),
                            'text': text
                        })
                    
                    fitz_page = doc_fitz[pi]
                    map_segments_to_bboxes(fitz_page, page, segments, segments_list)
                    page_w = float(fitz_page.rect.width)
                    page_h = float(fitz_page.rect.height)
                    
                    arranged_pages.append({
                        'page_num': pi + 1,
                        'segments': segments_list,
                        'page_width': page_w,
                        'page_height': page_h
                    })
                doc_fitz.close()
                    
            return jsonify({
                'success': True,
                'arranged_pages': arranged_pages
            })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': f"Failed to arrange PDF: {str(e)}"}), 500

@app.route('/api/render-page')
def render_page():
    file_id = request.args.get('file_id')
    pdf_type = request.args.get('type', 'orig') # 'orig' or 'arranged'
    page_num = int(request.args.get('page', 1))
    dpi = int(request.args.get('dpi', 150))
    
    file_path = os.path.join(UPLOAD_FOLDER, f"{file_id}_{pdf_type}.pdf")
    if not os.path.exists(file_path):
        return "PDF not found", 404
        
    try:
        doc = fitz.open(file_path)
        if page_num < 1 or page_num > len(doc):
            return "Invalid page number", 400
        page = doc[page_num - 1]
        
        zoom = dpi / 72
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        
        # Save to temporary bytes buffer
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        
        temp_img_path = os.path.join(UPLOAD_FOLDER, f"{file_id}_{pdf_type}_{page_num}_{dpi}.png")
        img.save(temp_img_path)
        doc.close()
        
        return send_file(temp_img_path, mimetype='image/png')
    except Exception as e:
        return str(e), 500

@app.route('/api/diff-page')
def diff_page():
    file_id = request.args.get('file_id')
    file_id_orig = request.args.get('file_id_orig', file_id)
    file_id_arr = request.args.get('file_id_arr', file_id)
    page_num = int(request.args.get('page', 1))
    dpi = int(request.args.get('dpi', 150))
    
    if not file_id_orig and not file_id:
        return "Missing file_id parameters", 400
        
    def resolve_pdf_path(fid, pref='orig'):
        p1 = os.path.join(UPLOAD_FOLDER, f"{fid}_arranged.pdf")
        p2 = os.path.join(UPLOAD_FOLDER, f"{fid}_orig.pdf")
        if pref == 'arranged':
            return p1 if os.path.exists(p1) else p2
        return p2 if os.path.exists(p2) else p1
        
    orig_path = resolve_pdf_path(file_id_orig, 'orig')
    arranged_path = resolve_pdf_path(file_id_arr, 'arranged')
    
    if not os.path.exists(orig_path) or not os.path.exists(arranged_path):
        return "PDFs not found", 404
        
    try:
        # Render both pages
        zoom = dpi / 72
        mat = fitz.Matrix(zoom, zoom)
        
        doc1 = fitz.open(orig_path)
        page1 = doc1[page_num - 1]
        pix1 = page1.get_pixmap(matrix=mat, alpha=False)
        img1 = Image.frombytes("RGB", [pix1.width, pix1.height], pix1.samples)
        doc1.close()
        
        doc2 = fitz.open(arranged_path)
        page2 = doc2[page_num - 1]
        pix2 = page2.get_pixmap(matrix=mat, alpha=False)
        img2 = Image.frombytes("RGB", [pix2.width, pix2.height], pix2.samples)
        doc2.close()
        
        # Calculate pixel diff
        diff = ImageChops.difference(img1, img2)
        diff_gray = diff.convert("L")
        
        # Any difference greater than threshold 2 is highlighted in red
        mask = diff_gray.point(lambda x: 255 if x > 2 else 0)
        
        red = Image.new("RGB", img1.size, (255, 0, 0))
        bg = img1.convert("L").convert("RGB")
        
        # Combine: original page in grayscale, difference mask in pure red
        highlighted = Image.composite(red, bg, mask)
        
        # Generate a unique diff image path based on comparison files
        diff_img_path = os.path.join(UPLOAD_FOLDER, f"{file_id_orig}_vs_{file_id_arr}_diff_{page_num}_{dpi}.png")
        highlighted.save(diff_img_path)
        
        return send_file(diff_img_path, mimetype='image/png')
    except Exception as e:
        return str(e), 500

@app.route('/api/download')
def download_pdf():
    file_id = request.args.get('file_id')
    filename = request.args.get('filename', 'arranged.pdf')
    
    arranged_path = os.path.join(UPLOAD_FOLDER, f"{file_id}_arranged.pdf")
    if not os.path.exists(arranged_path):
        return "Arranged file not found", 404
        
    # Append suffix to output filename
    base, ext = os.path.splitext(filename)
    out_name = f"{base}_arranged{ext}"
    
    return send_file(arranged_path, as_attachment=True, download_name=out_name)

@app.route('/api/compare-details')
def compare_details():
    file_id_orig = request.args.get('file_id_orig')
    file_id_arr = request.args.get('file_id_arr')
    page_num = int(request.args.get('page', 1))
    
    if not file_id_orig or not file_id_arr:
        return jsonify({'error': 'Missing file_id_orig or file_id_arr'}), 400
        
    def resolve_pdf_path(file_id, pref='orig'):
        p1 = os.path.join(UPLOAD_FOLDER, f"{file_id}_arranged.pdf")
        p2 = os.path.join(UPLOAD_FOLDER, f"{file_id}_orig.pdf")
        if pref == 'arranged':
            return p1 if os.path.exists(p1) else p2
        return p2 if os.path.exists(p2) else p1
        
    actual_path_orig = resolve_pdf_path(file_id_orig, 'orig')
    actual_path_arr = resolve_pdf_path(file_id_arr, 'arranged')
    
    if not os.path.exists(actual_path_orig) or not os.path.exists(actual_path_arr):
        return jsonify({'error': 'PDF files not found'}), 404
        
    try:
        doc_orig = fitz.open(actual_path_orig)
        doc_arr = fitz.open(actual_path_arr)
        
        if page_num < 1 or page_num > len(doc_orig) or page_num > len(doc_arr):
            doc_orig.close()
            doc_arr.close()
            return jsonify({'error': 'Invalid page number or page count mismatch'}), 400
            
        page_orig = doc_orig[page_num - 1]
        page_arr = doc_arr[page_num - 1]
        
        words_orig = page_orig.get_text("words")
        words_arr = page_arr.get_text("words")
        
        doc_orig.close()
        doc_arr.close()
        
        # Word alignment and comparison logic
        issues = []
        matched_arr_indices = set()
        orig_classifications = []
        
        for w_o in words_orig:
            txt_o = w_o[4].strip()
            if not txt_o:
                continue
                
            # Find the best matching word in words_arr by exact text, minimizing coordinate distance
            best_arr_idx = -1
            best_distance = 99999
            
            for idx_a, w_a in enumerate(words_arr):
                if idx_a in matched_arr_indices:
                    continue
                txt_a = w_a[4].strip()
                if txt_a == txt_o:
                    dist = abs(w_o[0] - w_a[0]) + abs(w_o[1] - w_a[1])
                    if dist < best_distance:
                        best_distance = dist
                        best_arr_idx = idx_a
                        
            if best_arr_idx != -1:
                matched_arr_indices.add(best_arr_idx)
                w_a = words_arr[best_arr_idx]
                
                # Check coordinate shift (threshold: 1.5 pt)
                dx = w_a[0] - w_o[0]
                dy = w_a[1] - w_o[1]
                if abs(dx) > 1.5 or abs(dy) > 1.5:
                    orig_classifications.append((w_o, 'shift', w_a))
                else:
                    orig_classifications.append((w_o, 'match', w_a))
            else:
                orig_classifications.append((w_o, 'missing', None))
                
        # Any words in words_arr that were never matched are 'added'
        added_words = []
        for idx_a, w_a in enumerate(words_arr):
            if idx_a not in matched_arr_indices:
                added_words.append(w_a)
                
        # Group contiguous original issues (missing or shifted)
        grouped_issues = []
        
        i = 0
        n_orig = len(orig_classifications)
        while i < n_orig:
            w_o, status, w_a = orig_classifications[i]
            
            if status == 'match':
                i += 1
                continue
                
            block_type = status
            block_words = [w_o]
            block_arr_words = [w_a] if w_a else []
            
            i += 1
            while i < n_orig and orig_classifications[i][1] == block_type:
                block_words.append(orig_classifications[i][0])
                if orig_classifications[i][2]:
                    block_arr_words.append(orig_classifications[i][2])
                i += 1
                
            text_str = " ".join(w[4] for w in block_words)
            x0 = min(w[0] for w in block_words)
            y0 = min(w[1] for w in block_words)
            x1 = max(w[2] for w in block_words)
            y1 = max(w[3] for w in block_words)
            
            issue_item = {
                'type': block_type,
                'text': text_str,
                'bbox_orig': [x0, y0, x1, y1]
            }
            
            if block_type == 'shift' and block_arr_words:
                ax0 = min(w[0] for w in block_arr_words)
                ay0 = min(w[1] for w in block_arr_words)
                ax1 = max(w[2] for w in block_arr_words)
                ay1 = max(w[3] for w in block_arr_words)
                issue_item['bbox_arr'] = [ax0, ay0, ax1, ay1]
                issue_item['dx'] = round(ax0 - x0, 1)
                issue_item['dy'] = round(ay0 - y0, 1)
                
            grouped_issues.append(issue_item)
            
        # Group contiguous added words in arranged PDF
        added_words.sort(key=lambda w: (w[1], w[0]))
        i = 0
        n_add = len(added_words)
        while i < n_add:
            w_a = added_words[i]
            block_words = [w_a]
            
            i += 1
            while i < n_add:
                curr = added_words[i]
                prev = added_words[i - 1]
                if abs(curr[1] - prev[1]) < 5 and abs(curr[0] - prev[2]) < 15:
                    block_words.append(curr)
                    i += 1
                else:
                    break
                    
            text_str = " ".join(w[4] for w in block_words)
            x0 = min(w[0] for w in block_words)
            y0 = min(w[1] for w in block_words)
            x1 = max(w[2] for w in block_words)
            y1 = max(w[3] for w in block_words)
            
            grouped_issues.append({
                'type': 'added',
                'text': text_str,
                'bbox_arr': [x0, y0, x1, y1]
            })
            
        return jsonify({
            'success': True,
            'page': page_num,
            'issues': grouped_issues
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)

