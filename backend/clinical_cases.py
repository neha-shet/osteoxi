"""
OsteoXAI Clinical Benchmark Cases & Medical Bone Radiography Generator
Provides high-fidelity clinical cases with radiological and histological ground truth.
"""

import io
import base64
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

class ClinicalCaseLibrary:
    def __init__(self):
        self.cases = self._init_case_metadata()

    def _init_case_metadata(self):
        return [
            {
                "id": "CASE-OS-01",
                "title": "Osteosarcoma (Conventional Osteoblastic)",
                "category": "Osteosarcoma",
                "patient": {
                    "age": 16,
                    "gender": "Male",
                    "site": "Distal Femoral Metaphysis (Right Knee)",
                    "history": "3-month history of worsening localized deep right knee pain, exacerbated at night, with a palpable tender firm swelling.",
                    "labs": "Serum Alkaline Phosphatase (ALP): 480 U/L (Elevated), LDH: 390 U/L",
                    "histology": "Malignant osteoid-producing spindle cell sarcoma with high mitotic rate and nuclear pleomorphism."
                },
                "radiology_summary": "Aggressive mixed osteolytic and osteosclerotic lesion in the distal femoral metaphysis with cortical destruction, Codman's triangle, and prominent sunburst periosteal reaction extending into the adjacent soft tissues.",
                "pathognomonic_sign": "Sunburst Spiculation & Codman Triangle",
                "generator_type": "osteosarcoma"
            },
            {
                "id": "CASE-EW-02",
                "title": "Ewing's Sarcoma (Diaphyseal)",
                "category": "Ewing's Sarcoma",
                "patient": {
                    "age": 12,
                    "gender": "Female",
                    "site": "Mid-Diaphyseal Fibula (Left Leg)",
                    "history": "6-week history of left calf aching, intermittent low-grade fevers (38.1°C), and palpable warmth over the lateral fibular shaft.",
                    "labs": "WBC: 12.8 x10^9/L, ESR: 52 mm/hr, CRP: 28 mg/L, LDH: 410 U/L",
                    "histology": "Small round blue cell neoplasm with CD99/MIC2 positivity and EWSR1-FLI1 gene fusion t(11;22)."
                },
                "radiology_summary": "Permeative, ill-defined 'moth-eaten' osteolysis along the middle third of the fibular diaphysis with classic multi-laminated 'onion-skin' periosteal reaction and large accompanying soft tissue mass.",
                "pathognomonic_sign": "Laminated 'Onion-Skin' Periosteal Reaction",
                "generator_type": "ewings"
            },
            {
                "id": "CASE-CS-03",
                "title": "Chondrosarcoma (Central Grade II)",
                "category": "Chondrosarcoma",
                "patient": {
                    "age": 54,
                    "gender": "Male",
                    "site": "Proximal Humerus Metaphysis (Left Shoulder)",
                    "history": "8-month insidious progression of dull shoulder ache and limited abduction, initially treated as rotator cuff tendinopathy.",
                    "labs": "ALP: 110 U/L (Normal), ESR: 14 mm/hr",
                    "histology": "Lobular cartilaginous matrix with moderate cellularity, binucleated chondrocytes, and permeation into surrounding haversian spaces."
                },
                "radiology_summary": "Expansile lobulated lesion with deep endosteal scalloping > two-thirds cortical thickness, accompanied by extensive rings-and-arcs and punctate matrix chondroid mineralization.",
                "pathognomonic_sign": "Rings & Arcs Chondroid Calcification",
                "generator_type": "chondrosarcoma"
            },
            {
                "id": "CASE-BEN-04",
                "title": "Osteochondroma (Benign Exostosis)",
                "category": "Benign Bone Lesion",
                "patient": {
                    "age": 22,
                    "gender": "Female",
                    "site": "Proximal Tibial Metaphysis (Medial)",
                    "history": "Painless hard bony lump noted medial to the right knee joint since adolescence, slowly growing proportionally with skeletal growth.",
                    "labs": "All inflammatory markers and bone enzymes within normal physiological limits.",
                    "histology": "Mature trabecular bone with continuous marrow cavity capped by a thin (<1.5 cm) organized hyaline cartilage cap."
                },
                "radiology_summary": "Pedunculated bony exostosis projecting away from the adjacent knee joint. Cortical and medullary continuity with the parent tibia confirmed, with thin regular cartilaginous cap and no soft tissue mass.",
                "pathognomonic_sign": "Cortico-Medullary Continuity & Geographic Margin",
                "generator_type": "benign"
            },
            {
                "id": "CASE-GCT-05",
                "title": "Giant Cell Tumor (Benign Aggressive)",
                "category": "Benign Bone Lesion",
                "patient": {
                    "age": 31,
                    "gender": "Female",
                    "site": "Distal Radial Epiphysis (Right Wrist)",
                    "history": "Pain and mild joint stiffness in right wrist with dorsal fullness following minor strain.",
                    "labs": "ALP: 88 U/L (Normal), Serum Calcium: 9.4 mg/dL",
                    "histology": "Mononuclear stromal cells interspersed with numerous uniformly distributed multinucleated osteoclast-like giant cells."
                },
                "radiology_summary": "Eccentric expansile osteolytic lesion abutting the subchondral articular plate of the distal radius with delicate 'soap-bubble' trabeculated appearance and non-sclerotic border.",
                "pathognomonic_sign": "Subarticular 'Soap-Bubble' Expansile Lysis",
                "generator_type": "gct"
            },
            {
                "id": "CASE-NORM-06",
                "title": "Normal Healthy Femur (Control)",
                "category": "Normal Bone",
                "patient": {
                    "age": 28,
                    "gender": "Male",
                    "site": "Femoral Shaft Diaphysis",
                    "history": "Screening radiograph performed following low-energy sports contusion with no osseous tenderness on examination.",
                    "labs": "All metabolic and inflammatory panels strictly normal.",
                    "histology": "Normal cortical bone with dense lamellar architecture and healthy hematopoietically active marrow elements."
                },
                "radiology_summary": "Smooth, continuous cortical margin of normal thickness throughout the femoral shaft. Uniform medullary canal with preserved delicate trabecular architecture. No osteolytic, blastic, or periosteal abnormalities.",
                "pathognomonic_sign": "Preserved Lamellar Cortical Architecture",
                "generator_type": "normal"
            }
        ]

    def get_case(self, case_id: str) -> dict:
        for c in self.cases:
            if c["id"] == case_id:
                return c
        return self.cases[0]

    def render_case_image(self, case_dict: dict, size=(384, 384)) -> np.ndarray:
        """
        Generate high-fidelity radiological X-ray simulation for a given case.
        Returns 2D float array in [0..1].
        """
        g_type = case_dict.get("generator_type", "normal")
        h, w = size
        
        # 1. Base X-ray soft tissue & bone background
        img = np.zeros((h, w), dtype=np.float32)
        
        # Soft tissue gradient background
        y_coords, x_coords = np.mgrid[:h, :w]
        tissue_bg = 0.08 + 0.06 * np.exp(-((x_coords - w/2) ** 2) / (w * 80.0))
        img += tissue_bg

        # 2. Main Bone Shaft (Femur / Tibia / Humerus)
        bone_mask = np.zeros((h, w), dtype=np.float32)
        bone_width = w * 0.28
        left_cortex = w/2 - bone_width/2
        right_cortex = w/2 + bone_width/2

        # Bone shape with slight flare at epiphysis/metaphysis (bottom)
        flare = 0.08 * (y_coords / h) ** 2 * w
        bone_region = (x_coords >= (left_cortex - flare)) & (x_coords <= (right_cortex + flare))
        
        # Medullary cavity vs Cortex
        cortex_thickness = 18.0
        inner_region = (x_coords >= (left_cortex - flare + cortex_thickness)) & (x_coords <= (right_cortex + flare - cortex_thickness))
        
        # Bone densities
        cortex_density = 0.78
        medullary_density = 0.42
        
        img[bone_region] = cortex_density
        img[inner_region] = medullary_density

        # Add fine trabecular bone texture
        noise = np.random.RandomState(101).randn(h, w) * 0.035
        trabeculae = ndimage.gaussian_filter(noise, sigma=(1.2, 3.5)) # Oriented along bone axis
        img[bone_region] += trabeculae[bone_region] * 1.5

        # 3. Pathological Lesion Injection based on category
        cx, cy = int(w * 0.52), int(h * 0.65) # Metaphyseal zone

        if g_type == "osteosarcoma":
            # Mixed blastic/lytic lesion, sunburst periosteal reaction, cortical disruption, Codman triangle
            lesion_r = int(w * 0.24)
            dist = np.sqrt((x_coords - cx)**2 + (y_coords - cy)**2)
            
            # Cortical destruction on right side
            destruction_mask = (dist < lesion_r) & (x_coords > cx - 15)
            img[destruction_mask] *= 0.45 # Lytic lucency
            
            # Dense osteoid tumor bone clouds (blastic density)
            blastic_centers = [(cx + 10, cy - 10), (cx + 25, cy + 15), (cx - 5, cy + 20)]
            for bx, by in blastic_centers:
                b_dist = np.sqrt((x_coords - bx)**2 + (y_coords - by)**2)
                b_mask = np.exp(-(b_dist**2) / (lesion_r * 8.0))
                img += b_mask * 0.40

            # Sunburst Periosteal Spiculation (radial rays extending into soft tissue)
            angles = np.linspace(-np.pi/3, np.pi/3, 24)
            for ang in angles:
                ray_x = cx + right_cortex - w/2 + np.cos(ang) * np.linspace(5, 55, 60)
                ray_y = cy + np.sin(ang) * np.linspace(5, 55, 60)
                for rx, ry in zip(ray_x, ray_y):
                    ix, iy = int(rx), int(ry)
                    if 0 <= ix < w and 0 <= iy < h:
                        img[max(0, iy-1):min(h, iy+2), max(0, ix-1):min(w, ix+2)] += 0.35

            # Codman's Triangle (triangular periosteal cuff)
            cuff_y = cy - lesion_r + 10
            cuff_x = int(right_cortex + flare[cuff_y, 0])
            for i in range(18):
                img[cuff_y - i, cuff_x : cuff_x + 18 - i] += 0.42

        elif g_type == "ewings":
            # Mid-diaphyseal permeative destruction + Onion-skin periosteal reaction
            cy = int(h * 0.50) # Mid diaphysis
            dist = np.abs(y_coords - cy) / (h * 0.18) + np.abs(x_coords - cx) / (w * 0.14)
            
            # Moth-eaten permeative punch-out holes
            perm_mask = dist < 1.0
            perm_noise = np.random.RandomState(202).uniform(0, 1, size=(h, w)) > 0.72
            img[perm_mask & perm_noise] -= 0.28
            img[perm_mask] -= 0.15 # Overall lucency

            # Onion-skin Laminated Periosteal Layers (parallel thin radiodense lines)
            for layer in [8, 16, 24, 32]:
                layer_mask = (np.abs(x_coords - (right_cortex + layer)) < 2.0) & (np.abs(y_coords - cy) < h * 0.16)
                img[layer_mask] += 0.30
                layer_mask_l = (np.abs(x_coords - (left_cortex - layer)) < 2.0) & (np.abs(y_coords - cy) < h * 0.16)
                img[layer_mask_l] += 0.30

        elif g_type == "chondrosarcoma":
            # Lobulated expansile lucency with Rings & Arcs calcifications
            cy = int(h * 0.55)
            r_main = w * 0.18
            dist = np.sqrt((x_coords - cx)**2 + (y_coords - cy)**2)
            lesion_mask = dist < r_main
            
            # Deep endosteal scalloping
            img[lesion_mask] = 0.32
            
            # Punctate & Rings/Arcs calcification clusters
            theta = np.linspace(0, 2*np.pi, 200)
            for arc_r in [12, 22, 32, 42]:
                arc_cx = cx + int(15 * np.cos(arc_r))
                arc_cy = cy + int(15 * np.sin(arc_r))
                arc_x = (arc_cx + arc_r * np.cos(theta)).astype(int)
                arc_y = (arc_cy + arc_r * np.sin(theta) * 0.7).astype(int)
                for ax, ay in zip(arc_x, arc_y):
                    if 0 <= ax < w and 0 <= ay < h and (ax - cx)**2 + (ay - cy)**2 < r_main**2:
                        img[max(0, ay-1):min(h, ay+2), max(0, ax-1):min(w, ax+2)] += 0.45

        elif g_type == "benign":
            # Osteochondroma: Pedunculated bony exostosis with intact continuous cortex
            ped_y = int(h * 0.60)
            ped_x = int(left_cortex - flare[ped_y, 0])
            for dy in range(-25, 26):
                length = int(45 * np.cos(dy / 25 * np.pi / 2.2))
                py = ped_y + dy
                px_start = ped_x - length
                px_end = ped_x + 5
                if 0 <= py < h:
                    img[py, max(0, px_start):min(w, px_end)] = cortex_density
                    # Medullary center of exostosis
                    if abs(dy) < 16:
                        img[py, max(0, px_start+8):min(w, px_end-5)] = medullary_density

            # Cartilage cap calcification rim
            cap_x = ped_x - 45
            for dy in range(-20, 21):
                py = ped_y + dy
                if 0 <= py < h and 0 <= cap_x < w:
                    img[py, max(0, cap_x-3):min(w, cap_x+3)] += 0.35

        elif g_type == "gct":
            # Giant Cell Tumor: Subarticular eccentric soap-bubble lucency
            cy = int(h * 0.75) # Subarticular close to joint
            cx_gct = int(w * 0.42)
            dist = np.sqrt((x_coords - cx_gct)**2 / 1.4 + (y_coords - cy)**2)
            gct_mask = dist < (w * 0.16)
            img[gct_mask] = 0.26 # Pure osteolytic lucency

            # Soap-bubble pseudotrabeculation lines
            for i in range(8):
                curve_y = cy + int(25 * np.sin(i))
                curve_x = cx_gct + int(25 * np.cos(i))
                cv_dist = np.abs(np.sqrt((x_coords - curve_x)**2 + (y_coords - curve_y)**2) - 18)
                img[(cv_dist < 1.5) & gct_mask] += 0.35

        elif g_type == "normal":
            # Clean, uniform, intact physiological cortex
            pass

        # Apply smooth X-ray blur and quantum mottle noise
        img = ndimage.gaussian_filter(img, sigma=0.8)
        quantum_mottle = np.random.RandomState(42).randn(h, w) * 0.015
        img += quantum_mottle

        return np.clip(img, 0.0, 1.0)

    def get_case_image_b64(self, case_dict: dict) -> str:
        img_np = self.render_case_image(case_dict)
        uint8_img = (img_np * 255).astype(np.uint8)
        pil_img = Image.fromarray(uint8_img)
        buf = io.BytesIO()
        pil_img.save(buf, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")
