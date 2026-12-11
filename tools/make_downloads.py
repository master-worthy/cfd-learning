#!/usr/bin/env python3
"""Build the download zips for a problem from the master copies in cases/ and the problem's data/ folder.

Usage (repository root):  python tools/make_downloads.py L1-P01
Zips are deterministic (fixed timestamps), so rebuilding without changes gives identical files.
"""
import os, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXED = (2026, 1, 1, 0, 0, 0)

PLANS = {
    'L1-P01': {
        'folder': 'src/content/problems/L1/P01-lid-driven-cavity',
        'zips': {
            'P01_geometry.zip': [('cases/L1-P01/geometry', 'P01_geometry')],
            'P01_fluent_meshes.zip': [('cases/L1-P01/fluent-meshes', 'P01_fluent_meshes')],
            'P01_openfoam_ESI.zip': [('cases/L1-P01/openfoam-esi', 'P01_openfoam_ESI')],
            'P01_openfoam_Foundation.zip': [('cases/L1-P01/openfoam-foundation', 'P01_openfoam_Foundation')],
            'P01_reference_data.zip': [('{folder}/data', 'P01_reference_data'), ('cases/L1-P01/reference', 'P01_reference_data'),
                                       ('tools/gci_celik2008.py', 'P01_reference_data/gci_celik2008.py')],
        },
    },
    'L1-P02': {
        'folder': 'src/content/problems/L1/P02-couette-poiseuille',
        'zips': {
            'P02_fluent_meshes.zip': [('cases/L1-P02/fluent-meshes', 'P02_fluent_meshes')],
            'P02_openfoam_ESI.zip': [('cases/L1-P02/openfoam-esi', 'P02_openfoam_ESI')],
            'P02_openfoam_Foundation.zip': [('cases/L1-P02/openfoam-foundation', 'P02_openfoam_Foundation')],
            'P02_reference_data.zip': [('{folder}/data', 'P02_reference_data'), ('cases/L1-P02/reference', 'P02_reference_data'),
                                       ('tools/gci_celik2008.py', 'P02_reference_data/gci_celik2008.py')],
        },
    },
    'L1-P04': {
        'folder': 'src/content/problems/L1/P04-flat-plate',
        'zips': {
            'P04_fluent_meshes.zip': [('cases/L1-P04/fluent-meshes', 'P04_fluent_meshes')],
            'P04_openfoam_ESI.zip': [('cases/L1-P04/openfoam-esi', 'P04_openfoam_ESI')],
            'P04_openfoam_Foundation.zip': [('cases/L1-P04/openfoam-foundation', 'P04_openfoam_Foundation')],
            'P04_reference_data.zip': [('{folder}/data', 'P04_reference_data'), ('cases/L1-P04/reference', 'P04_reference_data'),
                                       ('tools/gci_celik2008.py', 'P04_reference_data/gci_celik2008.py')],
        },
    },
    'L1-P03': {
        'folder': 'src/content/problems/L1/P03-laminar-pipe',
        'zips': {
            'P03_fluent_meshes.zip': [('cases/L1-P03/fluent-meshes', 'P03_fluent_meshes')],
            'P03_openfoam_ESI.zip': [('cases/L1-P03/openfoam-esi', 'P03_openfoam_ESI')],
            'P03_openfoam_Foundation.zip': [('cases/L1-P03/openfoam-foundation', 'P03_openfoam_Foundation')],
            'P03_reference_data.zip': [('{folder}/data', 'P03_reference_data'), ('cases/L1-P03/reference', 'P03_reference_data'),
                                       ('tools/gci_celik2008.py', 'P03_reference_data/gci_celik2008.py')],
        },
    },
    'L2-P02': {
        'folder': 'src/content/problems/L2/P02-turbulent-channel',
        'zips': {
            'L2P02_fluent_meshes.zip': [('cases/L2-P02/fluent-meshes', 'L2P02_fluent_meshes')],
            'L2P02_openfoam_ESI.zip': [('cases/L2-P02/openfoam-esi', 'L2P02_openfoam_ESI')],
            'L2P02_openfoam_Foundation.zip': [('cases/L2-P02/openfoam-foundation', 'L2P02_openfoam_Foundation')],
            'L2P02_reference_data.zip': [('{folder}/data', 'L2P02_reference_data'), ('cases/L2-P02/reference', 'L2P02_reference_data'),
                                         ('tools/gci_celik2008.py', 'L2P02_reference_data/gci_celik2008.py')],
        },
    },
    'L3-P01': {
        'folder': 'src/content/problems/L3/P01-heated-pipe',
        'zips': {
            'L3P01_fluent_meshes.zip': [('cases/L3-P01/fluent-meshes', 'L3P01_fluent_meshes')],
            'L3P01_openfoam_ESI.zip': [('cases/L3-P01/openfoam-esi', 'L3P01_openfoam_ESI')],
            'L3P01_openfoam_Foundation.zip': [('cases/L3-P01/openfoam-foundation', 'L3P01_openfoam_Foundation')],
            'L3P01_reference_data.zip': [('{folder}/data', 'L3P01_reference_data'), ('tools/l3p01_graetz.py', 'L3P01_reference_data/l3p01_graetz.py'),
                                         ('tools/gci_celik2008.py', 'L3P01_reference_data/gci_celik2008.py')],
        },
    },
    'L3-P02': {
        'folder': 'src/content/problems/L3/P02-heated-cavity',
        'zips': {
            'L3P02_fluent_meshes.zip': [('cases/L3-P02/fluent-meshes', 'L3P02_fluent_meshes')],
            'L3P02_openfoam_ESI.zip': [('cases/L3-P02/openfoam-esi', 'L3P02_openfoam_ESI')],
            'L3P02_openfoam_Foundation.zip': [('cases/L3-P02/openfoam-foundation', 'L3P02_openfoam_Foundation')],
            'L3P02_reference_data.zip': [('{folder}/data', 'L3P02_reference_data'), ('tools/gci_celik2008.py', 'L3P02_reference_data/gci_celik2008.py')],
        },
    },
    'L4-P02': {
        'folder': 'src/content/problems/L4/P02-sod-shock-tube',
        'zips': {
            'L4P02_fluent_meshes.zip': [('cases/L4-P02/fluent-meshes', 'L4P02_fluent_meshes')],
            'L4P02_openfoam_ESI.zip': [('cases/L4-P02/openfoam-esi', 'L4P02_openfoam_ESI')],
            'L4P02_openfoam_Foundation.zip': [('cases/L4-P02/openfoam-foundation', 'L4P02_openfoam_Foundation')],
            'L4P02_reference_data.zip': [('{folder}/data', 'L4P02_reference_data'), ('tools/sod_exact.py', 'L4P02_reference_data/sod_exact.py')],
        },
    },
    'L4-P03': {
        'folder': 'src/content/problems/L4/P03-supersonic-wedge',
        'zips': {
            'L4P03_fluent_meshes.zip': [('cases/L4-P03/fluent-meshes', 'L4P03_fluent_meshes')],
            'L4P03_openfoam_ESI.zip': [('cases/L4-P03/openfoam-esi', 'L4P03_openfoam_ESI')],
            'L4P03_openfoam_Foundation.zip': [('cases/L4-P03/openfoam-foundation', 'L4P03_openfoam_Foundation')],
            'L4P03_reference_data.zip': [('{folder}/data', 'L4P03_reference_data'), ('tools/oblique_shock.py', 'L4P03_reference_data/oblique_shock.py'),
                                         ('tools/gci_celik2008.py', 'L4P03_reference_data/gci_celik2008.py')],
        },
    },
    'L4-P04': {
        'folder': 'src/content/problems/L4/P04-taylor-couette',
        'zips': {
            'L4P04_fluent_meshes.zip': [('cases/L4-P04/fluent-meshes', 'L4P04_fluent_meshes')],
            'L4P04_openfoam_ESI.zip': [('cases/L4-P04/openfoam-esi', 'L4P04_openfoam_ESI')],
            'L4P04_openfoam_Foundation.zip': [('cases/L4-P04/openfoam-foundation', 'L4P04_openfoam_Foundation')],
            'L4P04_reference_data.zip': [('{folder}/data', 'L4P04_reference_data'), ('tools/gci_celik2008.py', 'L4P04_reference_data/gci_celik2008.py')],
        },
    },
    'L6-P01': {
        'folder': 'src/content/problems/L6/P01-binary-diffusion',
        'zips': {
            'L6P01_fluent_meshes.zip': [('cases/L6-P01/fluent-meshes', 'L6P01_fluent_meshes')],
            'L6P01_openfoam_ESI.zip': [('cases/L6-P01/openfoam-esi', 'L6P01_openfoam_ESI')],
            'L6P01_openfoam_Foundation.zip': [('cases/L6-P01/openfoam-foundation', 'L6P01_openfoam_Foundation')],
            'L6P01_reference_data.zip': [('{folder}/data', 'L6P01_reference_data'), ('tools/l6p01_exact.py', 'L6P01_reference_data/l6p01_exact.py'),
                                         ('tools/gci_celik2008.py', 'L6P01_reference_data/gci_celik2008.py')],
        },
    },
    'L6-P02': {
        'folder': 'src/content/problems/L6/P02-t-junction',
        'zips': {
            'L6P02_fluent_meshes.zip': [('cases/L6-P02/fluent-meshes', 'L6P02_fluent_meshes')],
            'L6P02_openfoam_ESI.zip': [('cases/L6-P02/openfoam-esi', 'L6P02_openfoam_ESI')],
            'L6P02_openfoam_Foundation.zip': [('cases/L6-P02/openfoam-foundation', 'L6P02_openfoam_Foundation')],
            'L6P02_reference_data.zip': [('{folder}/data', 'L6P02_reference_data'), ('tools/plot_l6p02.py', 'L6P02_reference_data/plot_l6p02.py'),
                                         ('tools/gci_celik2008.py', 'L6P02_reference_data/gci_celik2008.py')],
        },
    },
    'L4-P01': {
        'folder': 'src/content/problems/L4/P01-cylinder-re100',
        'zips': {
            'L4P01_fluent_meshes.zip': [('cases/L4-P01/fluent-meshes', 'L4P01_fluent_meshes')],
            'L4P01_openfoam_ESI.zip': [('cases/L4-P01/openfoam-esi', 'L4P01_openfoam_ESI')],
            'L4P01_openfoam_Foundation.zip': [('cases/L4-P01/openfoam-foundation', 'L4P01_openfoam_Foundation')],
            'L4P01_reference_data.zip': [('{folder}/data', 'L4P01_reference_data'), ('cases/L4-P01/runs/esi-v2412', 'L4P01_reference_data/runs')],
        },
    },
    'L5-P02': {
        'folder': 'src/content/problems/L5/P02-rising-bubble',
        'zips': {
            'L5P02_fluent_meshes.zip': [('cases/L5-P02/fluent-meshes', 'L5P02_fluent_meshes')],
            'L5P02_openfoam_ESI.zip': [('cases/L5-P02/openfoam-esi', 'L5P02_openfoam_ESI')],
            'L5P02_openfoam_Foundation.zip': [('cases/L5-P02/openfoam-foundation', 'L5P02_openfoam_Foundation'), ('tools/l5p02_foundation_init.py', 'L5P02_openfoam_Foundation/l5p02_foundation_init.py'), ('tools/l5p02_foundation_history.py', 'L5P02_openfoam_Foundation/l5p02_foundation_history.py')],
            'L5P02_reference_data.zip': [('{folder}/data', 'L5P02_reference_data'), ('cases/L5-P02/runs/esi-v2412', 'L5P02_reference_data/runs'),
                                         ('tools/plot_l5p02.py', 'L5P02_reference_data/plot_l5p02.py')],
        },
    },
    'L3-P03': {
        'folder': 'src/content/problems/L3/P03-counterflow-exchanger',
        'zips': {
            'L3P03_fluent_meshes.zip': [('cases/L3-P03/fluent-meshes', 'L3P03_fluent_meshes')],
            'L3P03_openfoam_ESI.zip': [('cases/L3-P03/openfoam-esi', 'L3P03_openfoam_ESI')],
            'L3P03_openfoam_Foundation.zip': [('cases/L3-P03/openfoam-foundation', 'L3P03_openfoam_Foundation')],
            'L3P03_reference_data.zip': [('{folder}/data', 'L3P03_reference_data'), ('tools/l3p03_exact.py', 'L3P03_reference_data/l3p03_exact.py'), ('tools/gci_celik2008.py', 'L3P03_reference_data/gci_celik2008.py')],
        },
    },
    'L6-P03': {
        'folder': 'src/content/problems/L6/P03-jet-mixing',
        'zips': {
            'L6P03_fluent_meshes.zip': [('cases/L6-P03/fluent-meshes', 'L6P03_fluent_meshes')],
            'L6P03_openfoam_ESI.zip': [('cases/L6-P03/openfoam-esi', 'L6P03_openfoam_ESI')],
            'L6P03_openfoam_Foundation.zip': [('cases/L6-P03/openfoam-foundation', 'L6P03_openfoam_Foundation')],
            'L6P03_reference_data.zip': [('{folder}/data', 'L6P03_reference_data'), ('tools/l6p03_exact.py', 'L6P03_reference_data/l6p03_exact.py'), ('tools/gci_celik2008.py', 'L6P03_reference_data/gci_celik2008.py')],
        },
    },
    'L3-P05': {
        'folder': 'src/content/problems/L3/P05-radiation-enclosure',
        'zips': {
            'L3P05_fluent_meshes.zip': [('cases/L3-P05/fluent-meshes', 'L3P05_fluent_meshes')],
            'L3P05_openfoam_ESI.zip': [('cases/L3-P05/openfoam-esi', 'L3P05_openfoam_ESI')],
            'L3P05_openfoam_Foundation.zip': [('cases/L3-P05/openfoam-foundation', 'L3P05_openfoam_Foundation')],
            'L3P05_reference_data.zip': [('{folder}/data', 'L3P05_reference_data'), ('tools/l3p05_exact.py', 'L3P05_reference_data/l3p05_exact.py')],
        },
    },
    'L5-P01': {
        'folder': 'src/content/problems/L5/P01-dam-break',
        'zips': {
            'L5P01_fluent_meshes.zip': [('cases/L5-P01/fluent-meshes', 'L5P01_fluent_meshes')],
            'L5P01_openfoam_ESI.zip': [('cases/L5-P01/openfoam-esi', 'L5P01_openfoam_ESI')],
            'L5P01_openfoam_Foundation.zip': [('cases/L5-P01/openfoam-foundation', 'L5P01_openfoam_Foundation')],
            'L5P01_reference_data.zip': [('{folder}/data', 'L5P01_reference_data'), ('cases/L5-P01/runs/esi-v2412', 'L5P01_reference_data/runs'),
                                         ('tools/plot_l5p01.py', 'L5P01_reference_data/plot_l5p01.py')],
        },
    },
    'L7-P01': {
        'folder': 'src/content/problems/L7/P01-piston-channel',
        'zips': {
            'L7P01_fluent_meshes.zip': [('cases/L7-P01/fluent-meshes', 'L7P01_fluent_meshes')],
            'L7P01_openfoam_ESI.zip': [('cases/L7-P01/openfoam-esi', 'L7P01_openfoam_ESI')],
            'L7P01_openfoam_Foundation.zip': [('cases/L7-P01/openfoam-foundation', 'L7P01_openfoam_Foundation')],
            'L7P01_reference_data.zip': [('{folder}/data', 'L7P01_reference_data'), ('cases/L7-P01/runs', 'L7P01_reference_data/runs'),
                                         ('tools/l7p01_exact.py', 'L7P01_reference_data/l7p01_exact.py')],
        },
    },
    'L7-P04': {
        'folder': 'src/content/problems/L7/P04-piston-layering',
        'zips': {
            'L7P04_fluent_meshes.zip': [('cases/L7-P04/fluent-meshes', 'L7P04_fluent_meshes')],
            'L7P04_openfoam_ESI.zip': [('cases/L7-P04/openfoam-esi', 'L7P04_openfoam_ESI')],
            'L7P04_openfoam_Foundation.zip': [('cases/L7-P04/openfoam-foundation', 'L7P04_openfoam_Foundation')],
            'L7P04_reference_data.zip': [('{folder}/data', 'L7P04_reference_data'), ('cases/L7-P04/runs', 'L7P04_reference_data/runs'),
                                         ('tools/l7p04_exact.py', 'L7P04_reference_data/l7p04_exact.py')],
        },
    },
    'L7-P02': {
        'folder': 'src/content/problems/L7/P02-smoothing-methods',
        'zips': {
            'L7P02_fluent_meshes.zip': [('cases/L7-P02/fluent-meshes', 'L7P02_fluent_meshes')],
            'L7P02_openfoam_ESI.zip': [('cases/L7-P02/openfoam-esi', 'L7P02_openfoam_ESI')],
            'L7P02_openfoam_Foundation.zip': [('cases/L7-P02/openfoam-foundation', 'L7P02_openfoam_Foundation')],
            'L7P02_reference_data.zip': [('{folder}/data', 'L7P02_reference_data'), ('cases/L7-P02/runs', 'L7P02_reference_data/runs'),
                                         ('tools/l7p02_summary.py', 'L7P02_reference_data/l7p02_summary.py')],
        },
    },
    'L7-P08': {
        'folder': 'src/content/problems/L7/P08-six-dof-spring',
        'zips': {
            'L7P08_fluent_meshes.zip': [('cases/L7-P08/fluent-meshes', 'L7P08_fluent_meshes')],
            'L7P08_openfoam_ESI.zip': [('cases/L7-P08/openfoam-esi', 'L7P08_openfoam_ESI')],
            'L7P08_openfoam_Foundation.zip': [('cases/L7-P08/openfoam-foundation', 'L7P08_openfoam_Foundation')],
            'L7P08_reference_data.zip': [('{folder}/data', 'L7P08_reference_data'), ('cases/L7-P08/runs', 'L7P08_reference_data/runs'),
                                         ('tools/l7p08_exact.py', 'L7P08_reference_data/l7p08_exact.py')],
        },
    },
    'L7-P03': {
        'folder': 'src/content/problems/L7/P03-remeshing-oscillating',
        'zips': {
            'L7P03_fluent_meshes.zip': [('cases/L7-P03/fluent-meshes', 'L7P03_fluent_meshes')],
            'L7P03_openfoam_ESI.zip': [('cases/L7-P03/openfoam-esi', 'L7P03_openfoam_ESI')],
            'L7P03_openfoam_Foundation.zip': [('cases/L7-P03/openfoam-foundation', 'L7P03_openfoam_Foundation')],
            'L7P03_reference_data.zip': [('{folder}/data', 'L7P03_reference_data'), ('cases/L7-P03/runs', 'L7P03_reference_data/runs'),
                                         ('tools/l7p03_summary.py', 'L7P03_reference_data/l7p03_summary.py')],
        },
    },
    'L7-P10': {
        'folder': 'src/content/problems/L7/P10-overset',
        'zips': {
            'L7P10_fluent_meshes.zip': [('cases/L7-P10/fluent-meshes', 'L7P10_fluent_meshes')],
            'L7P10_openfoam_ESI.zip': [('cases/L7-P10/openfoam-esi', 'L7P10_openfoam_ESI')],
            'L7P10_reference_data.zip': [('{folder}/data', 'L7P10_reference_data'), ('cases/L7-P10/runs', 'L7P10_reference_data/runs'),
                                         ('tools/l7p10_summary.py', 'L7P10_reference_data/l7p10_summary.py')],
        },
    },
    'L7-P12': {
        'folder': 'src/content/problems/L7/P12-sliding-vs-mrf',
        'zips': {
            'L7P12_fluent_meshes.zip': [('cases/L7-P12/fluent-meshes', 'L7P12_fluent_meshes')],
            'L7P12_openfoam_ESI.zip': [('cases/L7-P12/openfoam-esi', 'L7P12_openfoam_ESI')],
            'L7P12_openfoam_Foundation.zip': [('cases/L7-P12/openfoam-foundation', 'L7P12_openfoam_Foundation')],
            'L7P12_reference_data.zip': [('{folder}/data', 'L7P12_reference_data'), ('cases/L7-P12/runs', 'L7P12_reference_data/runs'),
                                         ('tools/l7p12_summary.py', 'L7P12_reference_data/l7p12_summary.py'), ('tools/wannier_exact.py', 'L7P12_reference_data/wannier_exact.py')],
        },
    },
    'L4-P05': {
        'folder': 'src/content/problems/L4/P05-sliding-mesh',
        'zips': {
            'L4P05_fluent_meshes.zip': [('cases/L4-P05/fluent-meshes', 'L4P05_fluent_meshes')],
            'L4P05_openfoam_ESI.zip': [('cases/L4-P05/openfoam-esi', 'L4P05_openfoam_ESI')],
            'L4P05_openfoam_Foundation.zip': [('cases/L4-P05/openfoam-foundation', 'L4P05_openfoam_Foundation')],
            'L4P05_reference_data.zip': [('{folder}/data', 'L4P05_reference_data'), ('cases/L4-P05/runs/esi-v2412', 'L4P05_reference_data/runs')],
        },
    },
    'L5-P04': {
        'folder': 'src/content/problems/L5/P04-fluidised-bed',
        'zips': {
            'L5P04_fluent_meshes.zip': [('cases/L5-P04/fluent-meshes', 'L5P04_fluent_meshes')],
            'L5P04_openfoam_ESI.zip': [('cases/L5-P04/openfoam-esi', 'L5P04_openfoam_ESI')],
            'L5P04_openfoam_Foundation.zip': [('cases/L5-P04/openfoam-foundation', 'L5P04_openfoam_Foundation')],
            'L5P04_reference_data.zip': [('{folder}/data', 'L5P04_reference_data'), ('tools/l5p04_exact.py', 'L5P04_reference_data/l5p04_exact.py'), ('tools/gci_celik2008.py', 'L5P04_reference_data/gci_celik2008.py')],
        },
    },
    'L5-P03': {
        'folder': 'src/content/problems/L5/P03-particle-settling',
        'zips': {
            'L5P03_fluent_meshes.zip': [('cases/L5-P03/fluent-meshes', 'L5P03_fluent_meshes')],
            'L5P03_openfoam_ESI.zip': [('cases/L5-P03/openfoam-esi', 'L5P03_openfoam_ESI')],
            'L5P03_openfoam_Foundation.zip': [('cases/L5-P03/openfoam-foundation', 'L5P03_openfoam_Foundation')],
            'L5P03_reference_data.zip': [('{folder}/data', 'L5P03_reference_data'), ('cases/L5-P03/runs/esi-v2412', 'L5P03_reference_data/runs')],
        },
    },
    'L9-P01': {
        'folder': 'src/content/problems/L9/P01-cd-nozzle',
        'zips': {
            'L9P01_fluent_meshes.zip': [('cases/L9-P01/fluent-meshes', 'L9P01_fluent_meshes')],
            'L9P01_openfoam_ESI.zip': [('cases/L9-P01/openfoam-esi', 'L9P01_openfoam_ESI')],
            'L9P01_openfoam_Foundation.zip': [('cases/L9-P01/openfoam-foundation', 'L9P01_openfoam_Foundation')],
            'L9P01_reference_data.zip': [('{folder}/data', 'L9P01_reference_data'), ('cases/L9-P01/runs', 'L9P01_reference_data/runs'),
                                         ('tools/l9p01_exact.py', 'L9P01_reference_data/l9p01_exact.py'),
                                         ('tools/l9p01_read.py', 'L9P01_reference_data/l9p01_read.py'),],
        },
    },
    'L12-P01': {
        'folder': 'src/content/problems/L12/P01-porous-plug',
        'zips': {
            'L12P01_fluent_meshes.zip': [('cases/L12-P01/fluent-meshes', 'L12P01_fluent_meshes')],
            'L12P01_openfoam_ESI.zip': [('cases/L12-P01/openfoam-esi', 'L12P01_openfoam_ESI')],
            'L12P01_openfoam_Foundation.zip': [('cases/L12-P01/openfoam-foundation', 'L12P01_openfoam_Foundation')],
            'L12P01_reference_data.zip': [('{folder}/data', 'L12P01_reference_data'), ('cases/L12-P01/runs', 'L12P01_reference_data/runs'),
                                         ('tools/l12p01_exact.py', 'L12P01_reference_data/l12p01_exact.py'),],
        },
    },
    'L13-P01': {
        'folder': 'src/content/problems/L13/P01-sloshing-tank',
        'zips': {
            'L13P01_fluent_meshes.zip': [('cases/L13-P01/fluent-meshes', 'L13P01_fluent_meshes')],
            'L13P01_openfoam_ESI.zip': [('cases/L13-P01/openfoam-esi', 'L13P01_openfoam_ESI')],
            'L13P01_openfoam_Foundation.zip': [('cases/L13-P01/openfoam-foundation', 'L13P01_openfoam_Foundation')],
            'L13P01_reference_data.zip': [('{folder}/data', 'L13P01_reference_data'), ('cases/L13-P01/runs', 'L13P01_reference_data/runs'),
                                         ('tools/l13p01_exact.py', 'L13P01_reference_data/l13p01_exact.py'),
                                         ('tools/l13p01_post.py', 'L13P01_reference_data/l13p01_post.py'),],
        },
    },
}


def add(z, src, arc):
    if os.path.isfile(src):
        info = zipfile.ZipInfo(arc, FIXED); info.external_attr = 0o644 << 16; info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, open(src, 'rb').read())
        return
    for dirpath, dirnames, files in os.walk(src):
        dirnames.sort()
        for fn in sorted(files):
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, src).replace(os.sep, '/')
            info = zipfile.ZipInfo(f'{arc}/{rel}', FIXED)
            info.external_attr = (0o755 if fn in ('Allrun', 'Allclean') else 0o644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, open(p, 'rb').read())


def build(pid):
    plan = PLANS[pid]
    out = os.path.join(ROOT, 'public/files', pid)
    os.makedirs(out, exist_ok=True)
    for name, parts in plan['zips'].items():
        path = os.path.join(out, name)
        with zipfile.ZipFile(path, 'w') as z:
            for src, arc in parts:
                add(z, os.path.join(ROOT, src.format(folder=plan['folder'])), arc)
        print(f'{name}: {os.path.getsize(path)/1024:.0f} KB')


if __name__ == '__main__':
    for pid in sys.argv[1:] or PLANS:
        build(pid)
