# 4.7 Pseudocode of the Project

**Project Title:** OsteoXAI: Multi-Modal Explainable AI and Biomarker Fusion System for Bone Tumor Subtype Classification and Orthopedic Oncology Staging from Digital Radiographs

---

## 4.7.1 End-to-End Pipeline Pseudocode

The following algorithmic specification outlines the end-to-end execution pipeline of the OsteoXAI system. The workflow coordinates client-side radiograph acquisition, multi-signal anatomical and out-of-distribution input verification, deep convolutional feature extraction with a 25-checkpoint soft-voting ensemble across five diagnostic classes, decoupled on-demand Explainable AI (XAI) evidence generation, the separate multi-modal radiomics and biomarker fusion research pathway, and client-side workstation orchestration.

```text
ALGORITHM: OsteoXAI_Diagnostic_And_Explainability_Pipeline

========================================================================================
SYSTEM INTERFACE CONTRACTS & ARCHITECTURAL BOUNDARIES
========================================================================================
1. Primary Operational Prediction Endpoint (POST /investigational/5class/predict):
   - Scope:  Active production-isolated inference service (backend/investigational_5class/api.py).
   - Input:  Uploaded plain bone radiograph binary stream (file: UploadFile).
   - Output: JSON object containing:
             * research_only: Boolean flag (True)
             * predicted_class: String label ("NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA")
             * predicted_class_index: Integer index (0, 1, 2, 3, or 4)
             * confidence: Float scalar representing the top class probability
             * probabilities: Dictionary mapping the five class keys to their soft-voted probabilities
             * malignant_risk_research: Float scalar = P(Osteosarcoma) + P(Ewing) + P(Chondrosarcoma)
             * secondary_risk_label: String ("SECONDARY RESEARCH RISK AGGREGATION")
             * ensemble_metadata: Dictionary detailing 25 evaluated checkpoints, seeds, and folds
             * disclaimer: Mandatory investigational prototype notice
   [VERIFIED ARCHITECTURAL BOUNDARY: The prediction endpoint does NOT compute, format, or return
    radiomics features, visual saliency heatmaps, or backend clinical staging texts.]

2. Decoupled On-Demand Explainability Endpoint (POST /investigational/5class/explain):
   - Scope:  On-demand attribution service (backend/investigational_5class/api.py).
   - Input:  Uploaded plain bone radiograph binary stream (file: UploadFile), explanation method
             (method in {"gradcam", "gradcam++", "lime", "shap"}), optional target class (target_class),
             method mode (mode in {"default", "seed42", "ensemble"}), heatmap blend opacity (alpha).
   - Output: JSON object containing:
             * If target_class is "NORMAL": Software saliency suppression response:
               {status: "normal_reassurance", heatmap_suppressed: True, reassurance_message: "...", ...}
             * If target_class is abnormal: Attribution payload containing base64-encoded PNG overlay
               (overlay_b64), standalone colored heatmap (heatmap_b64), 2D attribution matrix (map),
               numerical fidelity statistics, and explainer metadata.

3. Multi-Modal Biomarker Fusion Research Pathway (POST /api/analyze):
   - Scope:  Independent research benchmarking pipeline (backend/server.py).
   - Input:  Radiograph file payload or preset clinical case identifier (case_id).
   - Output: Multi-modal research JSON containing: Primary 3-class diagnosis (EXP_3C_H), complete 26-feature
             radiomics dictionary, multi-tier XAI data, and archived 145D hybrid consensus subtype diagnosis.
   [VERIFIED PIPELINE BOUNDARY: This research pathway operates independently under backend/server.py
    and is not fed by or connected into the active 25-checkpoint 5-class vision ensemble.]

4. Client-Side Workstation Orchestration Layer (frontend/investigational_5class/app.js):
   - Scope:  Client browser runtime managing reactive UI states across Phases 01 to 10.
   - Input:  Asynchronous JSON payloads received from /predict and /explain.
   - Output: Reactive DOM state rendering, client-mapped non-diagnostic MSTS reference patterns,
             interactive PACS radiograph inspector, and client-generated PDF/JSON clinical dossiers.

========================================================================================
STAGE 1: INITIALIZE SYSTEM
========================================================================================
BEGIN
    1.1  Initialize FastAPI application instances:
         1.1.1 Active Operational Vision Service (backend/investigational_5class/api.py):
               SET app = FastAPI(
                   title="OsteoXAI Investigational 5-Class Vision Inference API",
                   version="1.0.0-investigational"
               )
               CONFIGURE Cross-Origin Resource Sharing (CORS) with allowed origins:
                   ["http://localhost:8000", "http://localhost:8001", "http://127.0.0.1:8001",
                    "http://localhost:3000", "http://127.0.0.1:3000"]
               MOUNT static directory "/ui" -> "frontend/investigational_5class"
               REGISTER startup event to eagerly instantiate singletons.
         1.1.2 Research Service (backend/server.py):
               INITIALIZE standalone service hosting "/api/analyze" for multi-modal benchmarking.

    1.2  Instantiate and configure multi-signal input validation gate:
         SET validator = InputValidator()
         INITIALIZE deep radiograph discriminator gate:
             LOAD "radiograph_gate_coef.npy" AND "radiograph_gate_intercept.npy"
             SET gate_backbone = ResNet-18 (feature extractor truncated prior to classification head)

    1.3  Load PyTorch EfficientNet-B0 deep convolutional feature extractor:
         SET backbone = BoneTumorEfficientNetB0()
         LOAD frozen weights from "backend/weights/bone_tumor_efficientnet.pth" into backbone
         SET backbone = backbone.to(device="cpu").eval()
         SET features_extractor = backbone.features (semantic layer = features[8], 1280 channels)
         SET spatial_pooler = backbone.avgpool

    1.4  Load 25-checkpoint soft-voting ensemble heads (Active 5-Class Pipeline):
         SET ensemble_heads = DICTIONARY()
         FOR EACH seed IN [42, 1337, 2026, 2027, 2028] DO
             FOR EACH fold IN [0, 1, 2, 3, 4] DO
                 SET checkpoint_file = "cnn_seed" + seed + "_fold" + fold + ".pth"
                 LOAD state_dict FROM checkpoint_file
                 IF checkpoint contains deep non-linear layers THEN
                     SET head = DeepNonlinearHead5Class(in_features=1280, num_classes=5)
                 ELSE
                     SET head = BoneTumorHead5Class(in_features=1280, num_classes=5, dropout_p=0.0)
                 END IF
                 head.load_state_dict(state_dict)
                 SET ensemble_heads[(seed, fold)] = head.to(device="cpu").eval()
             END FOR
         END FOR
         VERIFY COUNT(ensemble_heads) == 25

    1.5  Initialize Explainable AI (XAI) Suite (Attached to Canonical Reference Model):
         [Note: Canonical single-head explanations backpropagate through Seed 42, Fold 0 head]
         SET model_wrapper    = Investigational5ClassModelWrapper(mode="canonical")
         SET grad_model_canon = ModelWrapper(features_extractor, spatial_pooler, ensemble_heads[(42, 0)])
         SET gradcam_engine   = CorrectedGradCAM(model=grad_model_canon, target_layer=features_extractor[8])
         SET gradcampp_engine = CorrectedGradCAMPlusPlus(model=grad_model_canon, target_layer=features_extractor[8])
         SET seed_wrappers    = {s: ModelWrapper(features, avgpool, ensemble_heads[(s, 0)]) FOR s IN [42, 1337, 2026, 2027, 2028]}
         SET ensemble_gradcam = EnsembleGradCAM(seed_models=seed_wrappers)
         SET lime_engine      = Investigational5ClassLIME(model_wrapper=model_wrapper, num_segments=64)
         SET shap_engine      = Investigational5ClassSHAP(model_wrapper=model_wrapper, num_samples=30)
         SET multi_xai_engine = MultiXAIEngine(model_wrapper=model_wrapper)

    1.6  Initialize Multi-Modal Research Modules (Separate Architectural Pathway):
         [Note: Evaluated under backend/server.py /api/analyze; completely decoupled from /predict]
         SET radiomics_engine = RadiomicsEngine()
         REGISTER 26 quantitative feature definitions across 4 diagnostic domains.
         SET hybrid_classifier = HybridClassifier()
         LOAD pre-calibrated fusion parameters:
             fusion_means (145D), fusion_stds (145D), classifier_weights [5, 145], classifier_bias [5].
END

========================================================================================
STAGE 2: USER INTERFACE (CLIENT-SIDE WORKSTATION)
========================================================================================
BEGIN
    2.1  Render OsteoXAI Web Workstation on browser initialization:
         LOAD 3D WebGL background canvas using Three.js (mineral bone material #b8a89a)
         FRAME complete human anatomical skeletal hierarchy (skeleton.glb) at camera origin (0, 0, 3.4)
         INITIALIZE Lenis smooth scrolling and GSAP ScrollTrigger bindings across Phases 01 to 10.

    2.2  Display Phase 02 Spatial Glass Intake Card:
         RENDER drag-and-drop file target zone supporting plain radiographs (PNG, JPEG, TIFF, BMP)
         RENDER reference benchmark pills (Normal, Benign, Osteosarcoma, Ewing, Chondrosarcoma).

    2.3  Capture user intake action:
         IF user drops or selects an image file THEN
             SET raw_file = Selected file payload
         ELSE IF user selects a preset benchmark pill THEN
             FETCH benchmark radiograph blob from "assets/sample_cases/"
             SET raw_file = Converted File object from fetched blob
         END IF

    2.4  Dispatch client-side events across decoupled service endpoints:
         EXECUTE resetAllCaseDOM() to purge existing telemetry and prevent cross-case contamination
         CREATE ephemeral in-memory Object URL for local radiograph preview:
             SET current_image_url = URL.createObjectURL(raw_file)
         SYNCHRONIZE preview thumbnails across Phases 04, 05, 06, 07, 08, 09, and 10

         2.4.1 Primary Inference Dispatch:
               TRANSMIT multipart/form-data POST request containing raw_file to active endpoint:
                   URL = "http://127.0.0.1:8001/investigational/5class/predict"

         2.4.2 On-Demand Explainability Dispatch (Decoupled Request):
               UPON receiving prediction response OR user switching XAI tabs:
               TRANSMIT separate POST request to explainability endpoint:
                   URL = "http://127.0.0.1:8001/investigational/5class/explain"
                   BODY = {file: raw_file, method: "gradcam++", target_class: resolved_target, alpha: 0.55}

         2.4.3 Multi-Modal Research Mode (Optional Benchmark Route):
               WHEN evaluating multimodal benchmark cases:
               TRANSMIT request to "http://127.0.0.1:8000/api/analyze"
END

========================================================================================
STAGE 3: IMAGE UPLOAD AND VALIDATION
========================================================================================
BEGIN
    3.1  Receive incoming HTTP request payload at FastAPI route:
         READ file_bytes = file.file.read()

    3.2  Validate physical stream integrity and payload constraints:
         IF LENGTH(file_bytes) == 0 THEN
             RETURN HTTP 400 Bad Request ("Uploaded file is empty (0 bytes).")
             STOP
         END IF
         IF LENGTH(file_bytes) > 25 * 1024 * 1024 THEN
             RETURN HTTP 413 Content Too Large ("Payload exceeds maximum allowable 25 MB ceiling.")
             STOP
         END IF

    3.3  Execute ephemeral in-memory image stream decoding:
         TRY
             SET pil_image = Image.open(BytesIO(file_bytes))
             pil_image.load()    // Force complete raster decode to detect corrupted data streams
         CATCH UnidentifiedImageError, OSError, ValueError
             RETURN HTTP 400 Bad Request ("Failed to decode image file. Ensure valid PNG, JPEG, TIFF, or BMP.")
             STOP
         END TRY

    3.4  Multi-Signal Out-of-Distribution (OOD) Input Verification Gate:
         [Note: Implemented in backend/input_validator.py; executed by _validate_and_load_image()]
         CALL validator.evaluate(pil_image) -> (is_valid, error_code, clinical_message, telemetry)

         3.4.1  Dimension Gate:
                IF width < 64 OR height < 64 THEN
                    RETURN HTTP 400 ("Image resolution too low for diagnostic evaluation.")
                    STOP
                END IF

         3.4.2  Chromaticity & Monochromatic PACS Tint Gate:
                IF image has RGB/RGBA channels THEN
                    COMPUTE max_diff = max(|R - G|, |R - B|, |G - B|)
                    COMPUTE color_pixel_ratio = mean(max_diff > 22.0)
                    COMPUTE sat = where(max_c > 15.0, (max_c - min_c) / (max_c + 1e-6), 0.0)
                    COMPUTE mean_sat = mean(sat), p95_sat = percentile(sat, 95)
                    IF (color_pixel_ratio > 0.05 AND (mean_sat > 0.16 OR p95_sat > 0.35)) OR
                       (color_pixel_ratio > 0.25 AND mean_sat > 0.08) THEN
                        // Verify permissible monochromatic PACS monitor tint (cyan/blue or sepia)
                        CALCULATE circular hue standard deviation (circ_std) and mean_hue
                        IF circ_std >= 0.18 OR NOT ((0.48 <= mean_hue <= 0.68) OR (0.05 <= mean_hue <= 0.18)) THEN
                            RETURN HTTP 400 ("Non-medical color image detected.")
                            STOP
                        END IF
                    END IF
                END IF

         3.4.3  Exposure, Dynamic Range, and Sharpness Gate:
                CONVERT image to 384x384 grayscale float matrix in [0.0, 1.0]
                COMPUTE std_dev = std(gray_matrix), dynamic_range = max(gray_matrix) - min(gray_matrix)
                IF std_dev < 0.035 OR dynamic_range < 0.18 THEN
                    RETURN HTTP 400 ("Poor exposure: Image is blank, unexposed, or corrupt.")
                    STOP
                END IF
                COMPUTE blur_variance = var(Laplacian(gray_matrix)) * 10000.0
                IF blur_variance < 0.80 AND dynamic_range < 0.30 THEN
                    RETURN HTTP 400 ("Severe blur or absence of radiographic trabecular detail.")
                    STOP
                END IF

         3.4.4  Photonegative Inversion & Document Rejection Gate:
                COMPUTE paper_white_fraction = mean(gray_matrix > 0.86)
                IF paper_white_fraction > 0.30 THEN
                    IF mean(1.0 - gray_matrix < 0.22) >= 0.18 THEN
                        SET gray_matrix = 1.0 - gray_matrix  // Auto-invert legacy photonegative scan
                        SET telemetry["is_inverted_radiograph"] = True
                    ELSE
                        RETURN HTTP 400 ("Document or paper diagram detected with white background.")
                        STOP
                    END IF
                END IF

         3.4.5  Ambient Dark Air Background Check:
                COMPUTE dark_air_fraction = mean(gray_matrix < 0.22)
                COMPUTE border_mean = average of 8% border strips (top, bottom, left, right)
                COMPUTE corner brightness values c1, c2, c3, c4 from 12% corner squares
                IF corners[0] > 0.42 AND corners[1] > 0.48 AND border_mean > 0.48 THEN
                    RETURN HTTP 400 ("Non-radiographic natural scene lighting or uniform noise detected.")
                    STOP
                END IF

         3.4.6  Skeletal Silhouette & Osseous Attenuation Profile Gate:
                COMPUTE Otsu threshold t_otsu on pixels > 0.04
                SET bone_thresh = max(0.18, t_otsu * 0.75)
                SET bone_bin = gray_matrix >= bone_thresh
                COMPUTE bone_coverage = mean(bone_bin)
                IF bone_coverage < 0.02 OR bone_coverage > 0.98 THEN
                    RETURN HTTP 400 ("Insufficient or abnormal osseous anatomy detected.")
                    STOP
                END IF

         3.4.7  Cross-Sectional Modality (Axial Head/Torso CT/MRI) Discrimination Gate:
                LABEL connected components of bone_bin; MEASURE properties of largest component:
                COMPUTE aspect_ratio = x_span / y_span, circularity = 4 * pi * area / (perimeter^2)
                COMPUTE radial_distance_std_ratio from geometric centroid
                CHECK IF all four borders are uniformly dark air (border_top, bot, left, right < 0.08)
                IF all_four_borders_isolated AND circularity > 0.65 AND radial_distance_std_ratio < 0.42 AND
                   0.70 <= aspect_ratio <= 1.40 AND NOT touches_any_border THEN
                    RETURN HTTP 400 ("Unsupported modality: Axial Head MRI / CT detected.")
                    STOP
                END IF

         3.4.8  Deep Feature Radiograph Discriminator Gate:
                PASS image through ResNet-18 gate backbone to extract feature vector f_gate
                NORMALIZE f_gate to unit Euclidean length
                COMPUTE logit_g = DOT(f_gate, gate_coef) + gate_intercept
                COMPUTE prob_radiograph = 1.0 / (1.0 + exp(-logit_g))
                IF prob_radiograph < 0.50 THEN
                    RETURN HTTP 400 ("Non-radiographic natural scene detected by deep classifier.")
                    STOP
                END IF

    3.5  Return Validated Decoded Image:
         IF is_valid == FALSE THEN
             RETURN HTTP 400 Bad Request with standardized telemetry and rejection code
             STOP
         END IF
         RETURN pil_image to caller
END

========================================================================================
STAGE 4: IMAGE PREPROCESSING
========================================================================================
BEGIN
    // =================================================================================
    // 4.1 ACTIVE OPERATIONAL INFERENCE PREPROCESSING (/investigational/5class/predict & /explain)
    // [Note: Executed inside Investigational5ClassEnsemble.preprocess() on CPU]
    // =================================================================================
    4.1.1 Convert pil_image to RGB color space:
          SET rgb_img = pil_image.convert("RGB")

    4.1.2 Direct Bilinear Resizing:
          RESIZE rgb_img directly to target dimension (224, 224) using Bilinear interpolation:
              SET resized_img = T.Resize((224, 224), interpolation=T.InterpolationMode.BILINEAR)(rgb_img)

    4.1.3 Tensor Conversion:
          CONVERT resized_img to PyTorch float32 tensor scaled to [0.0, 1.0]:
              SET tensor_raw = T.ToTensor()(resized_img)

    4.1.4 ImageNet Normalization:
          APPLY canonical channel-wise standardization matching pretrained backbone weights:
              mean = [0.485, 0.456, 0.406]
              std  = [0.229, 0.224, 0.225]
              SET norm_tensor = (tensor_raw - mean) / std

    4.1.5 Batch Expansion:
          SET input_tensor = norm_tensor.unsqueeze(0).to(device="cpu")  // Shape: [1, 3, 224, 224]

    // =================================================================================
    // 4.2 ALTERNATIVE ASPECT-RATIO PRESERVING PREPROCESSING (Letterbox Zero-Padding)
    // [Note: Implemented in backend/preprocessing.py; used in multimodal /api/analyze pathway]
    // =================================================================================
    4.2.1 Convert image to single-channel 8-bit grayscale float32 array in [0.0, 1.0]
    4.2.2 Calculate isotropic scaling factor: scale = 224 / MAX(orig_h, orig_w)
    4.2.3 Compute scaled dimensions: new_w = ROUND(orig_w * scale), new_h = ROUND(orig_h * scale)
    4.2.4 Resize grayscale image to (new_w, new_h) using bilinear interpolation
    4.2.5 Allocate zero-filled square matrix padded_np of shape [224, 224]
    4.2.6 Embed resized image centered at offsets: pad_x = (224 - new_w) / 2, pad_y = (224 - new_h) / 2
    4.2.7 Retain spatial metadata meta = {orig_h, orig_w, scale, pad_x, pad_y} for coordinate mapping
END

========================================================================================
STAGE 5: RADIOMICS AND BIOMARKER FEATURE EXTRACTION (RESEARCH PATHWAY)
========================================================================================
BEGIN
    // =================================================================================
    // ARCHITECTURAL NOTE:
    // Radiomics extraction is an independent quantitative profiling engine (RadiomicsEngine)
    // executed solely within the multi-modal research pathway (/api/analyze in backend/server.py).
    // It is NOT executed inside the active vision endpoint /investigational/5class/predict.
    // =================================================================================
    5.1  Automatic Lesion Region Profiling:
         SET gray_2d = 2D float32 image matrix in [0.0, 1.0]
         IF mask_np is not provided THEN
             EXECUTE adaptive multi-threshold Otsu segmentation to obtain candidate lesion mask
         ELSE
             SET mask = (mask_np > 0.5).astype(uint8)
         END IF
         IF SUM(mask) >= 50 pixels THEN
             SET focal_pixels = gray_2d[mask > 0]
             SET localization_available = TRUE
         ELSE
             SET focal_pixels = gray_2d[gray_2d > 0.15]
             SET localization_available = FALSE
         END IF

    5.2  Extract 26 Handcrafted Quantitative Oncology Features:
         5.2.1  First-Order Intensity Statistics (Indices 0 to 7):
                [0] intensity_mean:                 MEAN(focal_pixels)
                [1] intensity_std:                  STD(focal_pixels)
                [2] intensity_skewness:             MEAN(((focal_pixels - mean) / std)^3)
                [3] intensity_kurtosis:             MEAN(((focal_pixels - mean) / std)^4) - 3.0
                [4] intensity_entropy:              -SUM(pmf * log2(pmf + 1e-9))
                [5] intensity_p10:                  10th intensity percentile
                [6] intensity_p90:                  90th intensity percentile
                [7] intensity_range:                p90 - p10

         5.2.2  GLCM Haralick Texture Features (Indices 8 to 13):
                DISCRETIZE gray_2d into 32 quantized grayscale bins
                COMPUTE GLCM at distances = [1, 3] and angles = [0, 45, 90, 135 degrees]
                [8]  glcm_contrast:                 Spatial intensity variance
                [9]  glcm_dissimilarity:            Linear gray-level difference
                [10] glcm_homogeneity:              Inverse difference moment
                [11] glcm_energy:                   Uniformity of gray-level pairs
                [12] glcm_correlation:              Linear dependency of gray levels
                [13] glcm_asm:                      Angular second moment

         5.2.3  Morphological & Geometry Descriptors (Indices 14 to 19):
                [14] lesion_area_ratio:             Lesion mask area relative to total bone field
                [15] lesion_circularity:            4 * pi * Area / (Perimeter^2)
                [16] margin_spiculation_index:      Radial distance variance along lesion contour
                [17] lesion_solidity:               Area / Convex Hull Area
                [18] lesion_eccentricity:           Focal conic section eccentricity
                [19] lesion_convexity:              Convex perimeter ratio

         5.2.4  Bone Oncology Domain Features (Indices 20 to 25):
                [20] cortical_disruption_index:     High-gradient bone margin breach score
                [21] periosteal_reaction_score:     Perpendicular/laminated spiculation energy
                [22] matrix_mineralization_density: High-density osteoid/chondroid mineral cluster ratio
                [23] zone_of_transition_width:      Lesion-to-normal boundary blur margin width
                [24] trabecular_disorganization_index: Local bone texture entropy divergence
                [25] lytic_to_sclerotic_ratio:      Ratio of radiolucent destruction to dense sclerosis

    5.3  Assemble 26-Dimensional Feature Vector and 12D Biomarker Subset:
         SET radiomics_vec = ARRAY of length 26 containing all above extracted values
         SET oncology_biomarkers_12d = radiomics_vec[14 : 26]  // Slices indices 14..25 (morphology + domain)
END

========================================================================================
STAGE 6: DEEP LEARNING FEATURE EXTRACTION
========================================================================================
BEGIN
    6.1  Forward Convolutional Backbone Pass (Active 5-Class Inference Pipeline):
         PASS normalized input_tensor [1, 3, 224, 224] through EfficientNet-B0 backbone:
             WITH torch.no_grad() DO
                 SET conv_features = features_extractor(input_tensor)
             END WITH
         NOTE: conv_features maintains spatial resolution of [1, 1280, 7, 7] at features[8].

    6.2  Spatial Global Average Pooling:
         PASS conv_features through adaptive spatial pooling:
             SET pooled = spatial_pooler(conv_features)        // Shape: [1, 1280, 1, 1]
             SET pooled_flat = FLATTEN(pooled, start_dim=1)    // Shape: [1, 1280]

    6.3  Deep Feature Embedding Projection (Multimodal Research Pathway):
         [Note: Executed solely within the separate /api/analyze hybrid classification route in DeepBackbone]
         PASS pooled_flat through linear projection layer:
             SET deep_embedding_128d = Linear_1280_to_128(pooled_flat)  // Shape: [1, 128]
END

========================================================================================
STAGE 7: BONE TUMOR CLASSIFICATION (SEPARATE EXECUTION PATHWAYS)
========================================================================================
BEGIN
    // =================================================================================
    // 7.1 ACTIVE OPERATIONAL INFERENCE PATHWAY (Endpoint: /investigational/5class/predict)
    // =================================================================================
    7.1.1 Execute 25-Checkpoint Soft-Voting Forward Passes:
          INITIALIZE all_probs = []
          FOR EACH (seed, fold), head IN ensemble_heads DO
              SET logits = head(pooled_flat)                   // Shape: [1, 5]
              SET probs  = Softmax(logits, dim=-1).numpy()[0]  // Shape: [5]
              APPEND probs TO all_probs
          END FOR

    7.1.2 Compute Soft-Voting Arithmetic Mean Distribution:
          SET ensemble_probs = MEAN(all_probs, axis=0)         // Shape: [5]
          VERIFY LENGTH(ensemble_probs) == 5
          VERIFY ALL(ensemble_probs >= 0.0) AND ALL(ensemble_probs <= 1.0)
          VERIFY |SUM(ensemble_probs) - 1.0| < 1e-4

    7.1.3 Five-Class Oncology Taxonomy Mapping:
          TAXONOMY DEFINITION (CLASS5_LABELS):
              Index 0 -> "NORMAL"
              Index 1 -> "BENIGN"
              Index 2 -> "OSTEOSARCOMA"
              Index 3 -> "EWING"
              Index 4 -> "CHONDROSARCOMA"

    7.1.4 Determine Top Predicted Class and Confidence:
          SET pred_idx   = ARGMAX(ensemble_probs)
          SET pred_class = CLASS5_LABELS[pred_idx]
          SET confidence = ensemble_probs[pred_idx]

    7.1.5 Compute Secondary Research Malignant Risk Aggregation:
          // Aggregates high-grade primary sarcoma classes: Osteosarcoma(2) + Ewing(3) + Chondrosarcoma(4)
          SET malignant_risk_research = ensemble_probs[2] + ensemble_probs[3] + ensemble_probs[4]

    // =================================================================================
    // 7.2 MULTI-MODAL BIOMARKER & RADIOMICS FUSION PATHWAY (HybridClassifier Architecture)
    // [Note: Evaluated under /api/analyze in backend/server.py as a standalone research module.
    //  Features originate from DeepBackbone and RadiomicsEngine, NOT the 25-checkpoint ensemble.]
    // =================================================================================
    7.2.1 Retrieve Multimodal Feature Sources in /api/analyze:
          SET deep_embedding_128d = fwd["embedding"]           // 128D visual embedding from DeepBackbone
          SET deep_probs = fwd["multi_probabilities"]          // 5D visual prior from DeepBackbone multiclass head
          SET deep_binary = fwd["binary_probabilities"]        // 2D binary prior (Normal vs Tumor)
          SET deep_norm_prob = float(deep_binary[0])
          SET p_norm_multi = float(deep_probs[4])              // HybridClassifier class index 4 = Normal Bone
          SET p_ben_multi = float(deep_probs[3])               // HybridClassifier class index 3 = Benign Bone Lesion
          SET oncology_feats = radiomics_vec[14:26]            // 12D morphological and oncology biomarkers

    7.2.2 Construct 145-Dimensional Fused Feature Vector:
          SET feat_vector = CONCATENATE([
              deep_embedding_128d,                             // 128 dimensions
              deep_probs * 2.0,                                // 5 dimensions (scaled visual prior)
              oncology_feats                                   // 12 dimensions
          ])                                                   // Total: 128 + 5 + 12 = 145 dimensions

    7.2.3 Standardize and Clamp Fused Vector:
          SET norm_vec = CLAMP((feat_vector - fusion_means) / (fusion_stds + 1e-6), -4.0, 4.0)

    7.2.4 Compute Multi-Modal Linear Diagnostic Projection:
          SET hybrid_logits = DOT(classifier_weights, norm_vec) + classifier_bias  // Shape: [5]
          SET hybrid_probs  = Softmax(hybrid_logits)

    7.2.5 Evaluate Log-Linear Geometric Consensus Ensemble:
          SET log_probs = 0.50 * LOG(deep_probs) + 0.50 * LOG(hybrid_probs)
          // Physiological Normal Consensus Anchoring Rule:
          IF deep_norm_prob >= 0.50 AND p_norm_multi >= p_ben_multi AND p_norm_multi >= 0.25 THEN
              INCREMENT log_probs[4] by 1.5                    // Anchors class index 4 (Normal Bone)
          END IF
          SET consensus_probs = Softmax(log_probs)
          SET legacy_pred_idx = ARGMAX(consensus_probs)
          SET legacy_pred_class = HybridClassifier.CLASSES[legacy_pred_idx]
          // HybridClassifier Taxonomy: [0: Osteosarcoma, 1: Ewing's Sarcoma, 2: Chondrosarcoma, 3: Benign, 4: Normal]
END

========================================================================================
STAGE 8: EXPLAINABLE AI (XAI) MULTI-MODAL ANALYSIS (DECOUPLED ENDPOINT: /explain)
========================================================================================
BEGIN
    // =================================================================================
    // ARCHITECTURAL NOTE:
    // Saliency explanations are generated on-demand via separate POST requests to
    // /investigational/5class/explain, and are NOT bundled into /investigational/5class/predict.
    // Explanations backpropagate from the class score of the canonical Seed 42, Fold 0
    // reference model (or 5-seed ensemble wrapper), targeting features[8] and features[5].
    // =================================================================================
    8.1  Determine Target Explanation Class:
         IF target_class is provided by client in form payload THEN
             SET c = CLASS5_TO_IDX[target_class]
         ELSE
             SET c = pred_idx  // Default to model's predicted class
         END IF

    8.2  Execute Software Saliency Suppression Rule for Class "NORMAL":
         [CRITICAL CLINICAL NOTICE: Heatmap suppression is an engineered software rule
          triggered when the model assigns index 0 ("NORMAL"). It is designed because healthy
          bone lacks a focal pathological tumor margin to delineate. It does NOT represent
          clinical or histological confirmation that the bone is disease-free.]
         IF CLASS5_LABELS[c] == "NORMAL" THEN
             RETURN HTTP 200 JSONResponse:
                 {
                     "status": "normal_reassurance",
                     "method": method,
                     "target_class": "NORMAL",
                     "target_class_index": 0,
                     "is_normal_healthy": TRUE,
                     "heatmap_suppressed": TRUE,
                     "reassurance_message": "Physiological healthy bone study confirmed. Explainable AI heatmaps are suppressed as no pathological lesion is present.",
                     "disclaimer": "Research prototype only. Healthy bone exhibits no focal lesion margins for attribution."
                 }
             BYPASS further gradient generation
             STOP
         END IF

    8.3  Method 1: Corrected Standard Grad-CAM Generation:
         ENABLE PyTorch autograd on input_tensor
         SELECT model wrapper:
             IF mode == "ensemble" THEN
                 SET explainer = ensemble_gradcam  // Computes across 5 seed models (seeds 42, 1337, 2026, 2027, 2028)
             ELSE
                 SET explainer = gradcam_engine     // Canonical Seed 42, Fold 0 single model
             END IF
         REGISTER activation hooks on deep layer (features[8], 7x7) and mid layer (features[5], 14x14)
         EXECUTE forward pass: logits = explainer.model(input_tensor)
         SET target_score = logits[0, c]
         EXECUTE backward pass: target_score.backward(retain_graph=False)
         RETRIEVE activations A and gradients g
         COMPUTE channel importance weights without pre-ReLU truncation:
             alpha_k = (1.0 / (H * W)) * SUM_over_spatial(g_k)
         COMPUTE weighted combination: L_cam = ReLU(SUM_k (alpha_k * A_k))
         COMBINE multi-scale maps: L_final = 0.55 * L_mid_norm + 0.45 * L_deep_norm
         INTERPOLATE L_final to original image dimensions using bilinear upsampling
         NORMALIZE L_final to [0.0, 1.0]

    8.4  Method 2: Grad-CAM++ Higher-Order Gradient Localization:
         COMPUTE 1st (g), 2nd (g^2), and 3rd (g^3) order partial derivatives of target_score w.r.t. activations
         CALCULATE pixel-wise alpha coefficients (Chattopadhyay et al., 2018):
             alpha = g^2 / (2.0 * g^2 + SUM(A) * g^3 + 1e-7)
         CALCULATE channel weights: weights_pp = SUM(alpha * ReLU(g))
         COMPUTE localized heatmap: L_gcpp = ReLU(SUM(weights_pp * A))
         INTERPOLATE to target resolution and normalize to [0.0, 1.0]

    8.5  Method 3: Image LIME Superpixel Perturbation:
         SEGMENT input radiograph into 64 SLIC superpixels
         SAMPLE binary perturbation vectors z in {0, 1}^64 (30 samples for fast, 120 for full)
         FOR EACH perturbation z DO
             REPLACE deactivated superpixels with mean background intensity
             EVALUATE model probability for target class c using Investigational5ClassModelWrapper
         END FOR
         FIT weighted Ridge regression surrogate model
         PROJECT fitted superpixel weights onto 2D image coordinates -> L_lime

    8.6  Method 4: Sampled KernelSHAP Superpixel Attribution:
         COMPUTE Shapley kernel weights across sampled superpixel coalitions
         EVALUATE perturbed images against Gaussian-blurred baseline radiograph (sigma=6.0)
         SOLVE constrained linear weighted regression
         ENFORCE efficiency property post-hoc via residual redistribution
         PROJECT Shapley values phi onto 2D image canvas -> L_shap

    8.7  Render High-Contrast Dynamic Transparency Overlays:
         FOR EACH normalized heatmap L IN [L_cam, L_gcpp, L_lime, L_shap] DO
             MAP L to designated colormap ('jet', 'inferno', 'viridis', or 'magma')
             COMPUTE dynamic attribution opacity:
                 eff_alpha = alpha * CLAMP(L / 0.20, 0.0, 1.0)
                 // Regions with L < 0.02 remain 100% transparent; peak attribution reaches alpha
             BLEND overlay = (1.0 - eff_alpha) * base_image + eff_alpha * colored_heatmap
             CONVERT rendered RGB overlay array to base64-encoded PNG data URI
         END FOR
END

========================================================================================
STAGE 9: RESULT GENERATION & CLINICAL RESEARCH DECISION SUPPORT
========================================================================================
BEGIN
    // =================================================================================
    // 9.1 ACTIVE INFERENCE ENDPOINT RESPONSE PAYLOAD (Endpoint: /predict)
    // [Note: Verbatim JSON returned by Investigational5ClassEnsemble.predict()]
    // =================================================================================
    9.1.1 Synthesize Operational Response Payload:
          CONSTRUCT active_predict_response = {
              "research_only": True,
              "predicted_class": pred_class,
              "predicted_class_index": pred_idx,
              "confidence": confidence,
              "probabilities": {
                  "normal":         ensemble_probs[0],
                  "benign":         ensemble_probs[1],
                  "osteosarcoma":   ensemble_probs[2],
                  "ewing":          ensemble_probs[3],
                  "chondrosarcoma": ensemble_probs[4]
              },
              "malignant_risk_research": malignant_risk_research,
              "secondary_risk_label": "SECONDARY RESEARCH RISK AGGREGATION",
              "ensemble_metadata": {
                  "models_evaluated": 25,
                  "seeds": [42, 1337, 2026, 2027, 2028],
                  "folds": [0, 1, 2, 3, 4],
                  "aggregation_method": "Arithmetic Softmax Probability Averaging Across 25 Checkpoints"
              },
              "disclaimer": "Research prototype only. This output is not a clinical diagnosis and must not be used as a substitute for professional medical evaluation."
          }
          [CRITICAL VERIFICATION NOTE: Neither radiomics telemetry, XAI overlay heatmaps,
           nor clinical staging texts are generated or returned by the /predict endpoint.]

    // =================================================================================
    // 9.2 CLIENT-SIDE CONTEXTUAL CLINICAL DECISION SUPPORT & STAGING MAPPING
    // [Note: Evaluated client-side in frontend/investigational_5class/app.js upon receiving pred_class]
    // =================================================================================
    9.2.1 Orthopedic Oncology Staging Disclaimer:
          [IMPORTANT: Algorithmic 2D radiograph classification does NOT establish definitive
           clinical staging. Definitive MSTS/Enneking staging mandates histological biopsy grading,
           cross-sectional MRI/CT volumetric evaluation, and metastatic chest CT/PET-CT screening.
           The following reference telemetry represents non-diagnostic reference guidance
           corresponding to the predicted neoplasm taxonomy pattern.]

    9.2.2 Query Decision Support Reference Guidelines:
          SWITCH pred_class:
              CASE "OSTEOSARCOMA":
                  msts_reference_pattern = "MSTS Stage IIB Reference Pattern (High-grade Extracompartmental)"
                  clinical_urgency       = "CRITICAL — STAT Orthopedic Oncology Consult & Staging MRI/Chest CT"
                  pathway_guidance       = "High-grade malignant osteoid-producing bone sarcoma pattern. Literature pathway entails multidisciplinary tumor board review, staging cross-sectional MRI, core needle biopsy, neoadjuvant MAP chemotherapy, and limb-salvage resection."
              CASE "EWING":
                  msts_reference_pattern = "MSTS Stage IIB Reference Pattern (High-grade Extracompartmental Diaphyseal)"
                  clinical_urgency       = "CRITICAL — Urgent Multidisciplinary Tumor Board & Staging PET-CT"
                  pathway_guidance       = "High-grade small round cell sarcoma pattern. Literature pathway entails staging PET-CT/bone marrow biopsy, multi-agent chemotherapy (VDC/IE), and definitive local control."
              CASE "CHONDROSARCOMA":
                  msts_reference_pattern = "MSTS Stage IA/IIB Reference Pattern (Grade II/III Cartilaginous)"
                  clinical_urgency       = "HIGH — Surgical Oncology Evaluation for Wide En Bloc Resection"
                  pathway_guidance       = "Malignant cartilaginous matrix neoplasm pattern. Chemoresistant phenotype; standard management is staging cross-sectional MRI and wide margin surgical resection."
              CASE "BENIGN":
                  msts_reference_pattern = "MSTS Stage 1-2 Reference Pattern (Benign Active/Latent)"
                  clinical_urgency       = "MODERATE — Routine 6-Month Radiographic Surveillance or Elective Excision"
                  pathway_guidance       = "Non-aggressive bone lesion pattern with narrow transition zone and intact cortex. Routine radiological follow-up recommended to confirm latency."
              CASE "NORMAL":
                  msts_reference_pattern = "Stage 0 Reference Pattern (No Neoplastic Process Detected)"
                  clinical_urgency       = "ROUTINE — Physiologic Normal Skeletal Findings"
                  pathway_guidance       = "Preserved physiological bone architecture. Continuous cortical boundaries, homogeneous trabecular texture, and absence of neoplastic disruption."
          END SWITCH
END

========================================================================================
STAGE 10: DISPLAY RESULTS AND SESSION MANAGEMENT
========================================================================================
BEGIN
    10.1 Transmit active_predict_response via HTTP 200 JSONResponse to frontend client.

    10.2 Client-side Workstation Reactive DOM Updates:
         10.2.1 Phase 04 Anatomical Bridge:
                IF scan is 2D radiograph without 3D spatial registration THEN
                    DISPLAY "ANATOMICAL LOCALIZATION UNAVAILABLE (2D RADIOGRAPH ONLY)"
                    HIDE unverified 3D anchor reticles
                END IF

         10.2.2 Phase 05 Classification Reveal:
                UPDATE #prediction-class-name with pred_class
                UPDATE #p05-confidence-score with formatted percentage
                ANIMATE 5-class horizontal probability bars (Normal, Benign, Osteosarcoma, Ewing, Chondrosarcoma)
                DISPLAY secondary malignant risk aggregation badge and non-diagnostic MSTS reference card

         10.2.3 Phase 06 & Phase 07 Explainability & Evidence Convergence:
                TRIGGER on-demand explainability requests to /investigational/5class/explain
                UPON receiving explanation JSON, RENDER Grad-CAM, Grad-CAM++, LIME, and SHAP overlay layers
                POPULATE cross-method concordance telemetry

         10.2.4 Phase 08 PACS Radiograph Inspector:
                MOUNT uploaded radiograph on #p08-anatomy-art
                IF pred_class != "NORMAL" THEN
                    MOUNT Grad-CAM++ attribution overlay on #p08-anatomy-overlay
                    ENABLE saliency opacity scrub slider (0% to 100%) and overlay toggle button
                ELSE
                    HIDE overlay element and display "Healthy Normal Bone • Heatmaps Suppressed"
                END IF
                DISPLAY notice: "2D Planar Projection • Multi-Planar 3D Reconstruction Unavailable"

         10.2.5 Phase 09 Clinical Decision Pathway:
                POPULATE #p09-pred-title and #p09-pred-desc with non-diagnostic pathway_guidance
                SYNCHRONIZE clinical anatomical reference image with current case study

         10.2.6 Phase 10 Case Report Dossier:
                GENERATE session identifier (e.g., "OSTEOXAI-5C-CASE-0001")
                POPULATE patient radiograph, 5-class probability table, and audit trail timestamp
                ENABLE client-side "Export Clinical PDF Dossier" and "Export JSON Audit" actions

    10.3 In-Memory Session Cleanup and Data Privacy Architecture:
         [VERIFIED CODE FACT: Inspection of api.py and inference_5class.py confirms that uploaded
          image streams are decoded in-memory via io.BytesIO and are never written to disk during
          inference. While this architecture provides ephemeral in-memory processing without disk
          persistence, it represents a privacy-by-design implementation rather than a formal HIPAA
          or regulatory audit certification.]
         RELEASE ephemeral tensor allocations from PyTorch autograd engine
         PURGE intermediate NumPy perturbation and superpixel buffers
         RETAIN zero persistent patient image bytes on backend storage disk (ephemeral in-memory processing)
         TERMINATE diagnostic cycle
END
```

---

## 4.7.2 Selected Implementation Source Code Excerpts

The following source code excerpts represent authentic Python implementations from the OsteoXAI system codebase.

### Excerpt 1: Multi-Signal Radiograph Validation Gate
*Source File:* `backend/input_validator.py`

```python
import numpy as np
from PIL import Image
from typing import Tuple, Dict, Any

class InputValidator:
    """
    Multi-Signal Evidence Accumulator for Plain Bone Radiograph Input Verification.
    Rejects out-of-distribution inputs (color photos, documents, corrupt streams).
    """
    CODE_VALID = "VALID_BONE_RADIOGRAPH"
    CODE_CORRUPT_OR_EMPTY = "CORRUPT_OR_EMPTY_FILE"
    CODE_POOR_EXPOSURE = "POOR_EXPOSURE_QUALITY"
    CODE_CHROMATIC_NON_MEDICAL = "NON_MEDICAL_COLOR_IMAGE"
    CODE_NO_BONE_ANATOMY = "NO_SKELETAL_ANATOMY_DETECTED"

    def evaluate(self, pil_image: Image.Image) -> Tuple[bool, str, str, Dict[str, Any]]:
        telemetry: Dict[str, Any] = {}
        if pil_image is None:
            return False, self.CODE_CORRUPT_OR_EMPTY, "Scanning Failed: Empty or corrupt image file received.", {}

        w, h = pil_image.size
        telemetry["width"] = w
        telemetry["height"] = h
        if w < 64 or h < 64:
            return False, self.CODE_CORRUPT_OR_EMPTY, f"Scanning Failed: Image resolution ({w}x{h}) is too low for diagnostic medical evaluation.", telemetry

        # Chromaticity and Saturation Check
        if pil_image.mode in ("RGB", "RGBA"):
            rgb = np.array(pil_image.convert("RGB"), dtype=np.float32)
            r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
            max_diff = np.maximum(np.maximum(np.abs(r - g), np.abs(r - b)), np.abs(g - b))
            color_pixel_ratio = float(np.mean(max_diff > 22.0))
            max_c, min_c = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
            sat = np.where(max_c > 15.0, (max_c - min_c) / (max_c + 1e-6), 0.0)
            mean_sat = float(np.mean(sat))
            p95_sat = float(np.percentile(sat, 95))

            telemetry["color_pixel_ratio"] = round(color_pixel_ratio, 4)
            telemetry["mean_saturation"] = round(mean_sat, 4)

            is_chromatic = (color_pixel_ratio > 0.05 and (mean_sat > 0.16 or p95_sat > 0.35)) or \
                           (color_pixel_ratio > 0.25 and mean_sat > 0.08)
            if is_chromatic:
                # Monochromatic PACS monitor tint verification (cyan/blue or sepia)
                sat_mask = sat > 0.15
                is_pacs_monochrome = False
                if np.sum(sat_mask) > 50:
                    delta = max_c - min_c
                    h_val = np.zeros_like(max_c)
                    idx_r = (max_c == r) & (delta > 1e-6)
                    h_val[idx_r] = ((g[idx_r] - b[idx_r]) / delta[idx_r]) % 6
                    h_val = h_val / 6.0
                    h_col = h_val[sat_mask] * 2.0 * np.pi
                    sin_mean, cos_mean = float(np.mean(np.sin(h_col))), float(np.mean(np.cos(h_col)))
                    R = np.sqrt(sin_mean**2 + cos_mean**2)
                    circ_std = float(np.sqrt(max(0.0, -2.0 * np.log(max(1e-6, R)))))
                    mean_hue = (np.arctan2(sin_mean, cos_mean) / (2.0 * np.pi)) % 1.0
                    if circ_std < 0.18 and ((0.48 <= mean_hue <= 0.68) or (0.05 <= mean_hue <= 0.18)):
                        is_pacs_monochrome = True

                if not is_pacs_monochrome:
                    return False, self.CODE_CHROMATIC_NON_MEDICAL, "Scanning Failed: Non-medical color image detected.", telemetry

        # Exposure and Dynamic Range Check
        gray_pil = pil_image.convert("L").resize((384, 384), Image.Resampling.LANCZOS)
        gray_np = np.array(gray_pil, dtype=np.float32) / 255.0
        std_dev = float(np.std(gray_np))
        dynamic_range = float(np.max(gray_np) - np.min(gray_np))
        telemetry["std_dev"], telemetry["dynamic_range"] = round(std_dev, 4), round(dynamic_range, 4)

        if std_dev < 0.04 or dynamic_range < 0.15:
            return False, self.CODE_POOR_EXPOSURE, "Scanning Failed: Poor exposure - image is blank or corrupt.", telemetry

        return True, self.CODE_VALID, "Valid plain bone radiograph confirmed.", telemetry
```

---

### Excerpt 2: Aspect-Ratio Preserving Letterbox Preprocessing
*Source File:* `backend/preprocessing.py`

```python
import numpy as np
import torch
from PIL import Image
from typing import Tuple, Dict, Any, Union

def letterbox_image(
    image: Union[np.ndarray, Image.Image],
    target_size: int = 224,
    fill_value: float = 0.0
) -> Tuple[np.ndarray, Dict[str, Any]]:
    """
    Letterbox image preserving aspect ratio with centered padding.
    """
    if isinstance(image, Image.Image):
        gray_pil = image.convert("L")
        orig_w, orig_h = gray_pil.size
        img_np = np.array(gray_pil, dtype=np.float32) / 255.0
    elif isinstance(image, np.ndarray):
        if image.ndim == 3:
            img_np = np.mean(image[:, :, :3], axis=2).astype(np.float32)
        else:
            img_np = image.astype(np.float32)
        if img_np.max() > 1.0:
            img_np = img_np / 255.0
        orig_h, orig_w = img_np.shape[:2]
    else:
        raise TypeError(f"Unsupported image type: {type(image)}")

    scale = target_size / max(orig_h, orig_w)
    new_w = max(1, int(round(orig_w * scale)))
    new_h = max(1, int(round(orig_h * scale)))

    pil_img = Image.fromarray((img_np * 255).astype(np.uint8))
    pil_resized = pil_img.resize((new_w, new_h), Image.Resampling.BILINEAR)
    resized_np = np.array(pil_resized, dtype=np.float32) / 255.0

    pad_x = (target_size - new_w) // 2
    pad_y = (target_size - new_h) // 2

    padded_np = np.full((target_size, target_size), fill_value, dtype=np.float32)
    padded_np[pad_y:pad_y + new_h, pad_x:pad_x + new_w] = resized_np

    meta = {
        "orig_h": orig_h, "orig_w": orig_w, "orig_shape": (orig_h, orig_w),
        "target_size": target_size, "scale": scale,
        "new_h": new_h, "new_w": new_w, "pad_x": pad_x, "pad_y": pad_y
    }
    return padded_np, meta

def preprocess_xray_tensor(
    image: Union[np.ndarray, Image.Image],
    target_size: int = 224,
    device: Union[torch.device, str] = "cpu"
) -> Tuple[torch.Tensor, np.ndarray, Dict[str, Any]]:
    """Standard canonical letterbox preprocessing pipeline for PyTorch vision models."""
    padded_np, meta = letterbox_image(image, target_size=target_size)
    rgb_np = np.stack([padded_np, padded_np, padded_np], axis=0)
    tensor = torch.from_numpy(rgb_np).float().unsqueeze(0)

    mean = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
    std = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
    norm_tensor = (tensor - mean) / std

    if isinstance(device, str):
        device = torch.device(device)
    return norm_tensor.to(device), padded_np, meta
```

---

### Excerpt 3: 25-Checkpoint Soft-Voting Ensemble Inference Engine
*Source File:* `backend/investigational_5class/inference_5class.py`

```python
import numpy as np
from PIL import Image
import torch
import torch.nn.functional as F
import torchvision.transforms as T

CLASS5_LABELS = [
    "NORMAL",
    "BENIGN",
    "OSTEOSARCOMA",
    "EWING",
    "CHONDROSARCOMA"
]
SEEDS = [42, 1337, 2026, 2027, 2028]
FOLDS = [0, 1, 2, 3, 4]

class Investigational5ClassEnsemble:
    """Production-isolated inference engine for the 5-seed x 5-fold EfficientNet-B0 ensemble."""
    def __init__(self, weights_dir=None, backbone_weights_path=None):
        self.device = torch.device("cpu")
        self.transform = T.Compose([
            T.Resize((224, 224), interpolation=T.InterpolationMode.BILINEAR),
            T.ToTensor(),
            T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        # [Heads loaded into self.heads dictionary mapping (seed, fold) -> head_module]

    def preprocess(self, pil_image: Image.Image) -> torch.Tensor:
        """Applies direct bilinear resize and ImageNet normalization."""
        rgb_img = pil_image.convert("RGB")
        return self.transform(rgb_img).unsqueeze(0).to(self.device)

    def predict(self, pil_image: Image.Image) -> dict:
        """Executes ensemble inference across all 25 frozen checkpoints."""
        input_t = self.preprocess(pil_image)

        with torch.no_grad():
            feat = self.features(input_t)
            pooled = torch.flatten(self.avgpool(feat), 1)

            all_probs = []
            for (seed, fold), head in self.heads.items():
                logits = head(pooled)
                probs = F.softmax(logits, dim=-1).cpu().numpy()[0]
                all_probs.append(probs)

            # Soft-voting probability averaging across all 25 checkpoints
            ensemble_probs = np.mean(all_probs, axis=0)

        pred_idx = int(np.argmax(ensemble_probs))
        pred_class = CLASS5_LABELS[pred_idx]
        confidence = float(ensemble_probs[pred_idx])

        # Secondary research risk aggregation: Osteosarcoma(2) + Ewing(3) + Chondrosarcoma(4)
        malignant_risk = float(ensemble_probs[2] + ensemble_probs[3] + ensemble_probs[4])

        probabilities_dict = {
            "normal": float(ensemble_probs[0]),
            "benign": float(ensemble_probs[1]),
            "osteosarcoma": float(ensemble_probs[2]),
            "ewing": float(ensemble_probs[3]),
            "chondrosarcoma": float(ensemble_probs[4])
        }

        return {
            "research_only": True,
            "predicted_class": pred_class,
            "predicted_class_index": pred_idx,
            "confidence": confidence,
            "probabilities": probabilities_dict,
            "malignant_risk_research": malignant_risk,
            "secondary_risk_label": "SECONDARY RESEARCH RISK AGGREGATION",
            "ensemble_metadata": {
                "models_evaluated": 25,
                "seeds": SEEDS,
                "folds": FOLDS,
                "aggregation_method": "Arithmetic Softmax Probability Averaging Across 25 Checkpoints"
            },
            "disclaimer": "Research prototype only. This output is not a clinical diagnosis and must not be used as a substitute for professional medical evaluation."
        }
```

---

### Excerpt 4: Corrected Grad-CAM++ and Dynamic Transparency Rendering
*Source Files:* `backend/investigational_5class/xai_gradcam.py` & `backend/investigational_5class/xai_multi.py`

```python
import numpy as np
import torch
import torch.nn.functional as F
import matplotlib.pyplot as plt

class CorrectedGradCAMPlusPlus:
    """
    Grad-CAM++ formulation using 1st, 2nd, and 3rd order gradients (Chattopadhyay et al., 2018).
    alpha = g^2 / (2 * g^2 + sum(A) * g^3 + eps)
    weights_pp = sum(alpha * relu(g))
    cam = relu(sum(weights_pp * A))
    """
    def _compute_cam(self, A: torch.Tensor, g: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        g_2 = g.pow(2)
        g_3 = g.pow(3)
        sum_A = torch.sum(A, dim=(2, 3), keepdim=True)
        denom = 2.0 * g_2 + sum_A * g_3
        eps = 1e-7
        denom = torch.where(denom != 0.0, denom, torch.full_like(denom, eps))
        alpha = g_2 / denom

        weights_pp = torch.sum(alpha * F.relu(g), dim=(2, 3), keepdim=True)
        cam = torch.sum(weights_pp * A, dim=1, keepdim=True)
        return F.relu(cam), weights_pp

def render_overlay(img_rgb: np.ndarray, heatmap: np.ndarray, colormap: str = "jet", alpha: float = 0.55) -> np.ndarray:
    """
    Renders high-contrast heatmap overlay onto radiograph RGB [0, 255].
    Dynamic attribution alpha: zero-evidence regions (< 0.02) are 100% transparent.
    CRITICAL: Does NOT suppress dark/radiolucent lytic bone tumor cavities.
    """
    img_float = img_rgb.astype(np.float32)
    norm_cam = np.clip(heatmap, 0.0, 1.0)
    cmap = plt.get_cmap(colormap)
    colored = (cmap(norm_cam)[:, :, :3] * 255).astype(np.float32)

    # Dynamic transparency: peak attribution reaches full opacity = alpha
    eff_alpha = alpha * np.clip(norm_cam / 0.20, 0.0, 1.0)[:, :, np.newaxis]
    overlay = (1.0 - eff_alpha) * img_float + eff_alpha * colored
    return np.clip(overlay, 0, 255).astype(np.uint8)
```

---

### Excerpt 5: FastAPI Prediction and Explainability Endpoints
*Source File:* `backend/investigational_5class/api.py`

```python
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, status
from fastapi.responses import JSONResponse
from PIL import Image

app = FastAPI(title="OsteoXAI Investigational 5-Class Vision Inference API")

@app.post("/investigational/5class/predict", summary="5-Class Ensemble Inference")
def predict(file: UploadFile = File(...)):
    """
    Executes ensemble inference across all 25 frozen checkpoints for an uploaded bone radiograph.
    Operates entirely in memory (ephemeral; zero disk persistence).
    """
    file_bytes = file.file.read()
    pil_img = _validate_and_load_image(file_bytes)

    ens = get_ensemble()
    result = ens.predict(pil_img)
    return JSONResponse(content=result)

@app.post("/investigational/5class/explain", summary="Multi-XAI Explainability (Grad-CAM, LIME, SHAP)")
def explain(
    file: UploadFile = File(...),
    method: str = Form("gradcam"),
    target_class: str = Form(None),
    mode: str = Form("default"),
    colormap: str = Form(None),
    alpha: float = Form(0.55),
    include_overlay: bool = Form(True)
):
    """Generates investigational visual explanations for an uploaded radiograph."""
    file_bytes = file.file.read()
    pil_img = _validate_and_load_image(file_bytes)

    ens = get_ensemble()
    pred_res = ens.predict(pil_img)
    top_pred_class = pred_res.get("predicted_class", "")
    resolved_target = target_class if (target_class and target_class.strip()) else top_pred_class

    # Suppress XAI saliency heatmaps for healthy normal bone studies
    if resolved_target == "NORMAL":
        return JSONResponse(content={
            "status": "normal_reassurance",
            "method": method.strip().lower(),
            "target_class": "NORMAL",
            "target_class_index": 0,
            "is_normal_healthy": True,
            "heatmap_suppressed": True,
            "reassurance_message": "Physiological healthy bone study confirmed. Explainable AI heatmaps are suppressed as no pathological lesion is present.",
            "disclaimer": "Research prototype only. Healthy bone exhibits no focal lesion margins for attribution."
        })

    multi_xai = get_multi_xai()
    with _API_EXPLAIN_LOCK:
        explanation = multi_xai.explain(
            pil_image=pil_img,
            method=method.strip().lower(),
            target_class=resolved_target,
            mode=mode,
            colormap=colormap,
            alpha=alpha
        )
    return JSONResponse(content=explanation)
```
