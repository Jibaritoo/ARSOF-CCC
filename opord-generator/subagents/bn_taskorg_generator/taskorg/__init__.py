"""BN Order -> Company Task Organization generator.

Vertical slices implemented (see specs/ for full detail):
    1A - Receive BN Order (Text)
    1B - Identify Attached Units (incl. command relationship)
    1C - Identify Detached Units
    1D - Identify Support Assets (Direct + General Support)
    1E - Receive BN Order (Graphics)
    1F - Annex/Appendix Ingestion (blocked -- open design question)
    1G - Doctrine Templates (Subordinate Unit Hierarchy + Attached Unit Types)
    1H - Major Capabilities (Confirmed + Typical)
    1I - Generate Company Task Organization (Text)
    1J - Generate Company Task Organization (PowerPoint)
    1K - Assemble Personalized Task Organization for Requesting Unit
    1L - Reserved
"""
