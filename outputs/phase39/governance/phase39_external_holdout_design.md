# OSTEOXAI — MULTI-CENTER EXTERNAL HOLDOUT ARCHITECTURE
**Document ID:** OsteoXAI-EHD-P39  
**Version:** 1.0  
**Phase:** 39  

### 1. Partitioning Principles
When multi-center cohorts are acquired, data must be partitioned by **Institution**, **Patient**, and **Study**:
1. **Institution-Level Isolation:** To establish true out-of-distribution external generalization, training and external testing cohorts must be drawn from entirely separate clinical centers.
2. **Zero Cross-Split Patient Contamination:** All radiographic projections, follow-up visits, or multi-view studies belonging to a single patient must strictly reside within exactly one partition.
3. **Multi-Center Partitioning Blueprint:**
   - **Internal Development Pool (Institutions A & B):** 70% Training, 15% Internal Tuning / Cross-Validation.
   - **Independent External Holdout (Institutions C & D):** 15% Strictly External Test (Target: $\ge 15$, preferred $\ge 25$ unique patients per rare class).

### 2. Safeguarding the Existing Clean Reserve
The existing Phase 32 Clean Reserve ($N=507$) remains completely isolated and locked. External prospective acquisitions will form a distinct, dedicated **External Multi-Center Benchmark Partition** rather than contaminating historical development sets.
