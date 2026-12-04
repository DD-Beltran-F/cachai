.. rst-class:: hide-me

|rocket-takeoff-fill| Getting Started
====================================================================================================

.. raw:: html

   <div class="section-banner">
        <span class="section-banner-text">
            <i class="bi bi-rocket-takeoff-fill"></i> Getting Started
        </span>
   </div>


You will typically use the following imports when working with **cachai**:

.. code-block:: python
    :class: mock-block

    import cachai as ch
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt


To quickly test **cachai**, you can load one of the included datasets. Currently, the available
datasets are tailored for **Chord Diagrams** and **Michinoff Faces** use cases.

.. note::
   
   Downloading datasets requires an internet connection. If the files are already cached (i.e.,
   you've accessed them before), **cachai** will use the local copies, allowing offline work.

Here's a minimal example using the :class:`large_correlations` dataset to generate a Chord Diagram:

.. code-block:: python
    :class: in-block

    import cachai.data as chd
    import cachai.chplot as chp

    data = chd.load_dataset('large_correlations')

    chp.chord(data, threshold=0.25)

    plt.show()

.. raw:: html

    <div class="fig-out-block">
        <figure>
            <img src="_static/documentation/gs_chord.png"
                style="max-width:clamp(40%,300px,100%);height:auto;">
        </figure>
    </div>

And here's a minimal example using the :class:`lithium` dataset to generate a Michinoff Faces
(in dataset-based mode):

.. code-block:: python
    :class: in-block

    import cachai.data as chd
    import cachai.chplot as chp

    # Since 'lithium' contains more than 1000 rows, we'll reduce it for demonstration purposes only
    data = chd.load_dataset('lithium').drop(columns=['CNAME'])[:16]

    features = {
        'color'     : '[Fe/H]',
        'cheeks'    : 'M',
        'eyebrow_h' : 'e',
    }

    chp.michinoff(features, data, size=1.7)

.. raw:: html

    <div class="fig-out-block">
        <figure>
            <img src="_static/documentation/gs_michi.png"
                style="max-width:clamp(55%,400px,100%);height:auto;">
        </figure>
    </div>

.. hint::
   Want to learn how to use **cachai**? Check out the :doc:`examples section <../examples>`.