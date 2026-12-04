# Basic imports
import numpy as np
from   matplotlib import pyplot as plt
# Cachai imports
from   cachai._core.chord import ChordDiagram
from   cachai._core.michinoff import MichinoffFace, MichinoffGrid
from   cachai.gadgets import PolarText
from   cachai.utilities import validate_kwargs

#=== Plots =========================================================================================

def chord(
        corr_matrix,names=None,colors=None,*,ax=None,radius=1,position=(0,0),optimize=True,
        filter=True,bezier_n=30,threshold=0.1,node_linewidth=10,node_gap=0.1,node_labelpad=0.2,
        blend=True,blend_resolution=200,chord_linewidth=1,chord_alpha=0.7,positive_hatch=None,
        negative_hatch='---',fontsize=15,font=None,scale='linear',max_rho=0.4,max_rho_radius=0.7,
        min_dist=15,off_alpha=0.1,show_axis=False,legend=False,positive_label=None,
        negative_label=None,rasterized=False,**kwargs,
    ):
    """
    A Chord Diagram from a correlation matrix, with customizable threshold, style, and colors.
    
    In science, high-dimensional data are common, the choice of visualization tools directly affects
    both interpretation and communication. Chord diagrams are particularly valuable for illustrating
    weighted, non-directional connections --- such as (anti-)correlations --- between variables,
    treating parameters as nodes and their correlations as links.

    Parameters
        corr_matrix : :class:`numpy.ndarray` or :class:`pandas.DataFrame`
            Correlation matrix for the chord diagram. This matrix has to be 2-dimensional, not
            empty, symmetric, and filled just with ``int`` or ``float`` values.
        names / n : :class:`list`, optional
            Names for each node (default: ``"Ni"`` for the i-th node)
        colors / c : :class:`list`, optional
            Custom colors for nodes. Default is the *seaborn* HLS palette: :raw-html:`<span class="hls-cbar"></span>`
    
    Returns
        :class:`ChordDiagram`:viewsource:`cachai._core.chord.ChordDiagram`
            An instance of the ``ChordDiagram`` class

    Other Parameters
        ax : :class:`matplotlib.axes.Axes`
            Axes to plot on (default: current pyplot axis)
        radius / r : :class:`float`
            Radius of the diagram (default: ``1.0``)
        position / p : :class:`tuple`
            Position of the center of the diagram (default: ``(0,0)``)
        optimize : :class:`bool`
            Whether to optimize node order (default: ``True``)
        filter : :class:`bool`
            Whether to remove nodes with no correlation (default: ``True``)
        bezier_n : :class:`int`
            Bezier curve resolution (default: ``30``)
        threshold / th : :class:`float`
            Minimum correlation threshold to display (default: ``0.1``)
        node_linewidth / nlw : :class:`float`
            Line width for nodes (default: ``10``)
        node_gap / ngap : :class:`float`
            Gap between nodes (0-1) (default: ``0.1``)
        node_labelpad / npad : :class:`float`
            Label position adjustment (default: ``0.2``)
        blend : :class:`bool`
            Whether to blend chord colors (default: ``True``)
        blend_resolution : :class:`int`
            Color blend resolution (default: ``200``)
        chord_linewidth / clw : :class:`float`
            Line width for chords (default: ``1``)
        chord_alpha / calpha : :class:`float`
            Alpha of the facecolor for chords (default: ``0.7``)
        positive_hatch : :class:`str`
            Hatch for positive correlated chords (default: ``None``)
        negative_hatch : :class:`str`
            Hatch for negative correlated chords (default: ``"---"``)
        fontsize : :class:`int`
            Label font size (default: ``15``)
        font : :class:`dict` or :class:`str`
            Label font parameters (default: ``None``)
        scale : :class:`str`
            Scale use to set chord's thickness, wheter "linear" or "log" (default: ``"linear"``)
        max_rho : :class:`float`
            Maximum chord's thickness (default: ``0.4``) 
        max_rho_radius : :class:`float`
            Maximum normalized radius of the chords relative to center (default: ``0.7``)
        min_dist : :class:`float`
            Minimum angle distance (in degrees) from which apply radius rule (default: ``15``)
        off_alpha : :class:`float`
            Alpha for non-highlighted chords (default: ``0.1``)
        show_axis : :class:`bool`
            Whether to show the axis (default: ``False``)
        legend : :class:`bool`
            Adds default positive and negative labels in the legend (default: ``False``)
        positive_label : :class:`str`
            Adds positive label in the legend (default: ``None``)
        negative_label : :class:`str`
            Adds negative label in the legend (default: ``None``)
        rasterized : :class:`bool`
            Whether to force rasterized (bitmap) drawing for vector graphics output (default: ``False``)
    
    Notes
        When ``optimize = True``, nodes are automatically reordered to place strongly correlated
        variables closer together. The algorithm is based on
        `Prim's algorithm <https://en.wikipedia.org/wiki/Prim%27s_algorithm>`_, which builds a
        *Minimum Spanning Tree* (MST) by iteratively connecting the closest unvisited node to the
        existing group.

        First, the correlation matrix is converted into a distance matrix:

        .. math:: d_{ij} = 1 - |\\rho_{ij}|

        where :math:`\\rho_{ij}` is the correlation coefficient between nodes :math:`i` and
        :math:`j`. This way, both strong positive and negative correlations correspond to short
        distances.

        The algorithm starts with the node having the smallest total distance to all others. It then
        repeatedly adds the unvisited node with the shortest distance to any already selected node,
        until all nodes have been included.

        Finally, the resulting sequence is used as the new node ordering. This tends to place
        strongly correlated variables next to each other, making patterns and relationships easier
        to identify.

        **Disclaimer**: The algorithm uses Prim's node-selection strategy to build an ordering
        directly, rather than explicitly constructing and traversing the MST.



    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    First, import **cachai** and the necessary libraries.
    
    .. code-block:: python
        :class: mock-block

        import matplotlib.pyplot as plt
        import cachai.chplot as chp


    The only mandatory parameter for ``chord()`` is the correlation matrix. Assuming you already
    have your matrix, this line will show the default plot (in some IDLEs you need to
    add ``plt.show()``):

    .. code-block:: python
        :class: in-block

        chp.chord(corr_matrix)

    .. raw:: html

        <div class="fig-out-block">
            <figure>
                <img src="../../_static/documentation/example_chord_01.png"
                    style="max-width:clamp(40%,300px,100%);height:auto;">
            </figure>
        </div>

    Now, if you want to add a legend distinguishing positive and negative correlations, just set
    ``legend = True``. Check the next example:

    .. code-block:: python
        :class: in-block

        plt.figure(figsize=(6,6))

        chp.chord(
            corr_matrix,
            threshold      = 0.3,
            negative_hatch = '///',
            legend         = True,
            rasterized     = True,
        )

        plt.legend(loc='center', bbox_to_anchor=[0.5,0], ncols=2, fontsize=13, handletextpad=0)
        plt.show()

    .. raw:: html

        <div class="fig-out-block">
            <figure>
                <img src="../../_static/documentation/example_chord_02.png"
                    style="max-width:clamp(40%,300px,100%);height:auto;">
            </figure>
        </div>

    To see more examples on how to use ``chplot.chord()`` check out the
    :doc:`examples section <../../examples>`.


    Methods
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. currentmodule:: cachai._core.chord

    .. automethod:: ChordDiagram.highlight_chord
        :noindex:
        :private-members:
    .. automethod:: ChordDiagram.highlight_node
        :noindex:
    .. automethod:: ChordDiagram.highlight_threshold
        :noindex:
    .. automethod:: ChordDiagram.set_chord_alpha
        :noindex:
    """
    # Process parameters
    params = {
        'corr_matrix'      : corr_matrix,
        'names'            : names,
        'colors'           : colors,
        'ax'               : ax if ax is not None else plt.gca(),
        'radius'           : radius,
        'position'         : position,
        'optimize'         : optimize,
        'filter'           : filter,
        'bezier_n'         : bezier_n,
        'threshold'        : threshold,
        'node_linewidth'   : node_linewidth,
        'node_gap'         : node_gap,
        'node_labelpad'    : node_labelpad,
        'blend'            : blend,
        'blend_resolution' : blend_resolution,
        'chord_linewidth'  : chord_linewidth,
        'chord_alpha'      : chord_alpha,
        'positive_hatch'   : positive_hatch,
        'negative_hatch'   : negative_hatch,
        'fontsize'         : fontsize,
        'font'             : font,
        'scale'            : scale,
        'max_rho'          : max_rho,
        'max_rho_radius'   : max_rho_radius,
        'min_dist'         : min_dist,
        'off_alpha'        : off_alpha,
        'show_axis'        : show_axis,
        'legend'           : legend,
        'positive_label'   : positive_label,
        'negative_label'   : negative_label,
        'rasterized'       : rasterized,
    }
    
    # Alternative kwargs aliases
    aliases = {
        'names'           : 'n',
        'colors'          : 'c',
        'radius'          : 'r',
        'position'        : 'p',
        'threshold'       : 'th',
        'node_linewidth'  : 'nlw',
        'node_gap'        : 'ngap',
        'node_labelpad'   : 'npad',
        'chord_linewidth' : 'clw',
        'chord_alpha'     : 'calpha',
    }
    
    for key in aliases:
        if aliases[key] in kwargs: params[key] = kwargs.pop(aliases[key])

    # Check for wrong kwargs
    validate_kwargs(kwargs.keys(),params.keys(),aliases)

    return ChordDiagram(**params)

def michinoff(
        features,data=None,*,colors={},ax=None,figure=None,edegecolor='black',background='white',
        linewidth=1.0,clip_on=True,position=(0,0),size=1,tags=None,ranges={},exclude=[],cmap=None,
        auto_adjust=False,rasterized=False,**kwargs,
    ):
    """
    `Chernoff faces <https://en.wikipedia.org/wiki/Chernoff_face>`_ but using cats.
    The input is Python dictionary.

    As datasets grow in dimensionality and complexity, representing their underlying structure in an
    intuitive and compact form becomes progressively challenging. Chernoff faces, created by
    `H. Chernoff (1973) <https://www.jstor.org/stable/2284077>`_, offer a creative solution to this
    problem by exploiting the human ability to recognize subtle differences in facial features.
    Multiple variables can thus be encoded into facial features such as eye size, facial shape, or
    mouth curvature.

    Our implementation, the Michinoff Faces module, adapts the Chernoff-face concept to cat-like
    faces. The name *Michinoff* combines “`michi <https://www.asale.org/damer/michi>`_”, a common
    colloquial name for cats in Chile and across Latin America, with “Chernoff”, after the original
    visualization method.

    Parameters
        features : :class:`dict`
            Dictionary defining the facial features and their corresponding values. Available
            features are:
                - ``eyebrow_h`` : Height of the eyebrows (default: ``0.4``)
                - ``eyebrow_i`` : Inclination of the eyebrows (default: ``0.5``)
                - ``eye_size``  : Size of the eyes (default: ``0.5``)
                - ``gaze``      : Direction of the gaze (default: ``0.5``)
                - ``nose``      : Size of the nose (default: ``0.36``)
                - ``muzzle``    : Shape of the muzzle (default: ``0.5``)
                - ``tongue``    : Length of the tongue (default: ``0.0``)
                - ``cheeks``    : Shape of the cheeks (default: ``0.5``)
                - ``chin``      : Shape of the chin (default: ``0.3``)
                - ``whiskers``  : Curvature of the whiskers (default: ``0.1``)
                - ``ears``      : Shape of the ears (default: ``0.0``)
                - ``color``     : Custom head color (default: ``None``)

            Feature values must be numbers between :math:`0.0` and :math:`1.0`, except for
            ``color``, which must be a valid Matplotlib color. Unspecified features retain their
            default values.

            In dataset-based mode, string values can instead be used to reference columns in
            ``data``, allowing each row to define a different face. If a column is linked to
            ``color`` the default color palette will be used: :raw-html:`<span class="michi-cbar"></span>`,
            unless a custom color palette is specified using ``cmap``.

        data : :class:`numpy.ndarray`, :class:`pandas.DataFrame` or :class:`astropy.table.Table`, optional
            Tabular dataset containing the values used to generate multiple faces. Each row represents
            one face, while columns provide the values associated with the features defined in
            ``features``. Required when using dataset-based mode.

    Returns
        :class:`MichinoffFace`:viewsource:`cachai._core.michinoff.MichinoffFace`
            An instance of the MichinoffFace class when using individual-face mode.

        :class:`MichinoffGrid`:viewsource:`cachai._core.michinoff.MichinoffGrid`
            An instance of the MichinoffGrid class when using dataset-based mode.

    Other Parameters
        colors / c : :class:`dict`
            Custom colors for individual parts of the face.
            Available color keys are:
                - ``head``     : Head color (default: :raw-html:`<span class="cs" style="--bg:#ffc022"></span>` :class:`"#ffc022"`)
                - ``ear``      : Inner ear color (default: :raw-html:`<span class="cs" style="--bg:#f5c4e1"></span>` :class:`"#f5c4e1"`)
                - ``nose``     : Nose color (default: :raw-html:`<span class="cs" style="--bg:#e897c4"></span>` :class:`"#e897c4"`)
                - ``eye``      : Eye color (default: :raw-html:`<span class="cs" style="--bg:white"></span>` :class:`"white"`)
                - ``pupil``    : Pupil color (default: :raw-html:`<span class="cs" style="--bg:#333333"></span>` :class:`"#333333"`)
                - ``eyebrow``  : Eyebrow color (default: :raw-html:`<span class="cs" style="--bg:#ff9b31"></span>` :class:`"#ff9b31"`)
                - ``whiskers`` : Whisker color (default: :raw-html:`<span class="cs" style="--bg:black"></span>` :class:`"black"`)
                - ``tongue``   : Tongue color (default: :raw-html:`<span class="cs" style="--bg:#f7b799"></span>` :class:`"#f7b799"`)
                - ``muzzle``   : Muzzle color (default: :raw-html:`<span class="cs" style="--bg:black"></span>` :class:`"black"`)

            Colors must be
            `valid Matplotlib colors <https://matplotlib.org/stable/users/explain/colors/colors.html#colors-def>`_.
            These values override the default palette shown above.
            When ``color`` is specified in ``features``, it sets the head color and automatically
            derives a darker eyebrow color, unless explicitly overridden in ``colors``.

        ax : :class:`matplotlib.axes.Axes`
            Axes to plot the individual face on (default: current pyplot axis).
            Only used in individual-face mode.

        figure / fig : :class:`matplotlib.figure.Figure`
            Figure used to determine the initial grid dimensions in dataset-based mode
            (default: current figure). A new figure is created automatically to accommodate
            the dataset.

        edgecolor / ec : Any valid Matplotlib color specification
            Edge color for the face components (default: :raw-html:`<span class="cs" style="--bg:black"></span>` :class:`"black"`).

        background / bg : Any valid Matplotlib color specification
            Background color of the axis in individual-face mode, or of the axes in dataset-based
            mode (default: :raw-html:`<span class="cs" style="--bg:white"></span>` :class:`"white"`)

        linewidth / lw : :class:`float`
            Line width for the face components (default: ``1.0``).

        clip_on : :class:`bool`
            Whether to clip the face components to the axes boundaries (default: ``True``).

        position / p : :class:`tuple`
            Position of the center of the face (default: ``(0,0)``).
            Only used in individual-face mode.

        size / s : :class:`float`
            Overall size of the face (default: ``1.0``).

        tags / tag : :class:`list`
            Labels displayed below each face in dataset-based mode (default: ``None``).

        ranges : :class:`dict`
            Custom ranges for normalizing dataset columns (default: Empty ``{}``).
            Used to define the minimum and maximum values for individual features.

            Check :doc:`cachai.utilities.minmax() <cachai.utilities.minmax>`.

        exclude : :class:`list`
            Columns to exclude from automatic normalization (default: Empty ``[]``).
            Excluded columns retain their original values.

            Check :doc:`cachai.utilities.minmax() <cachai.utilities.minmax>`.

        cmap : :class:`str` or :class:`matplotlib.colors.Colormap`
            Colormap or palette used to map numerical values to face colors in dataset-based mode.
            Default: :raw-html:`<span class="michi-cbar"></span>`

        rasterized : :class:`bool`
            Whether to force rasterized (bitmap) drawing for vector graphics output
            (default: ``False``).

        auto_adjust : :class:`bool`
            Whether to automatically adjust the axis limits and aspect (default: ``False``).
            Only used in individual-face mode.

    Notes
        Michinoff automatically determines the plotting mode based on the values provided in
        ``features``:

        - **Individual-face mode**: All feature values are numerical (except ``color``). A single
          Michinoff face is generated using the provided values.
        - **Dataset-based mode**: At least one feature value is a string referencing a column in
          ``data``. A grid of faces is generated, with each cell representing one observation.

        In dataset-based mode, numerical feature values are shared across all faces, while string
        values are interpreted as column names. The special ``color`` feature can also reference
        a column, mapping its normalized values through ``cmap``. Alternatively, a valid Matplotlib 
        color string can be provided to assign a fixed color to all faces.

        All numerical feature values are expected to be normalized between :math:`0.0` and 
        :math:`1.0`.

    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    First, import **cachai** and the necessary libraries.

    .. code-block:: python
        :class: mock-block

        import matplotlib.pyplot as plt
        import cachai.chplot as chp


    The simplest way to generate a Michinoff face is by providing a dictionary with the desired
    facial features. Unspecified features retain their default values.

    .. code-block:: python
        :class: in-block

        features = {
            'eye_size'  : 0.8,
            'eyebrow_i' : 0.9,
            'gaze'      : 0.2,
            'tongue'    : 0.7,
            'ears'      : 0.6,
            'chin'      : 0.5,
        }

        chp.michinoff(features, auto_adjust=True)
        plt.show()

    .. raw:: html

        <div class="fig-out-block">
            <figure>
                <img src="../../_static/documentation/example_michi_01.png"
                    style="max-width:clamp(40%,300px,100%);height:auto;">
            </figure>
        </div>

    In this case, ``auto_adjust = True`` modifies the axis limits and sets the aspect ratio
    to "equal" so that the face is displayed correctly.
    In dataset-based mode, this is always ``True`` for all faces of the grid.

    You can also customize the colors and overall appearance of the face (i.e. *position*, *size*,
    etc.).

    .. code-block:: python
        :class: in-block

        features = {
            'eye_size' : 0.8,
            'color'    : '#b0d9a8',
        }

        chp.michinoff(
            features,
            colors      = {'nose': '#e76f51'},
            position    = (2.5, 3),
            size        = 1.5,
            linewidth   = 2,
            auto_adjust = True,
        )

        plt.show()

    .. raw:: html

        <div class="fig-out-block">
            <figure>
                <img src="../../_static/documentation/example_michi_02.png"
                    style="max-width:clamp(40%,300px,100%);height:auto;">
            </figure>
        </div>


    For larger datasets, Michinoff can automatically generate a grid of faces. In this case,
    feature values are specified using the names of the corresponding dataset columns.
    Assuming you already have your dataset loaded as ``data``:

    .. code-block:: python
        :class: in-block

        features = {
            'eyebrow_h' : 'z_max',
            'eye_size'  : 0.6,
            'gaze'      : 'L_z',
            'tongue'    : 'T_eff',
            'cheeks'    : '[Fe/H]',
            'whiskers'  : 'Age',
            'ears'      : '[alpha/Fe]',
            'color'     : 'B-V'
        }

        chp.michinoff(
            features,
            data,
            background = '#e4e4e4',
            linewidth  = 0.7,
            tags       = data['id'],
        )

        plt.show()

    .. raw:: html

        <div class="fig-out-block">
            <figure>
                <img src="../../_static/documentation/example_michi_03.png"
                    style="max-width:clamp(60%,400px,100%);height:auto;">
            </figure>
        </div>


    To see more examples on how to use ``chplot.michinoff()`` check out the
    :doc:`examples section <../../examples>`.


    Methods
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. currentmodule:: cachai._core.michinoff

    .. automethod:: MichinoffFace.set_color
        :noindex:
    .. automethod:: MichinoffFace.adjust
        :noindex:
    """
    params = {
        'colors'      : colors,
        'edgecolor'   : edegecolor,
        'background'  : background,
        'linewidth'   : linewidth,
        'size'        : size,
        'clip_on'     : clip_on,
        'rasterized'  : rasterized,
    }

    is_all_numbers = np.all([not isinstance(v,str) for k,v in features.items() if k != 'color'])

    # Individual-face mode
    if is_all_numbers:
        params.update({
            'ax'          : ax if ax is not None else plt.gca(),
            'position'    : position,
            'auto_adjust' : auto_adjust,
        })

    # Dataset-based mode
    elif not is_all_numbers:
        params.update({
            'figure'   : figure if figure is not None else plt.gca().figure,
            'tags'     : tags,
            'ranges'   : ranges,
            'exclude'  : exclude,
            'cmap'     : cmap,
        })

    # Alternative kwargs aliases
    aliases = {
        'colors'     : 'c',
        'edgecolor'  : 'ec',
        'background' : 'bg',
        'linewidth'  : 'lw',
        'position'   : 'p',
        'size'       : 's',
        'figure'     : 'fig',
        'tags'       : 'tag',
    }

    for key in aliases:
        if aliases[key] in kwargs: params[key] = kwargs.pop(aliases[key])

    # Check for wrong kwargs
    validate_kwargs(kwargs.keys(),params.keys(),aliases)

    # Individual-face mode
    if is_all_numbers:
        return MichinoffFace(features,**params)

    # Dataset-based mode
    elif not is_all_numbers:
        return MichinoffGrid(features,data,**params)


#=== Utilities =====================================================================================

def polartext(radius,angle,text,center=(0,0),pad=0.0,**kwargs):
    """
    Place text at specified polar coordinates relative to a center point.

    Parameters
        radius : :class:`float`
            Radius coordinate from the center.
        theta : :class:`float`
            Angle in degrees (0° at positive x-axis, increasing counterclockwise).
        text : :class:`str`
            Text to diplay.
        center : :class:`tuple`, optional
            Center coordinates (x,y) (default: ``(0,0)``).
        pad : :class:`float`, optional
            Padding value: positive for outward displacement, negative for inward (default: ``0.0``).
    
    Returns
        :class:`PolarText`:viewsource:`cachai.gadgets.PolarText`
            An instance of Polar Text (base: :class:`matplotlib.text.Text`)

    Other Parameters
        ``**kwargs``
            Keyword arguments of :class:`matplotlib.text.Text`.
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import matplotlib.pyplot as plt
        import cachai.chplot as chp

        plt.plot([0,1], [0,1], linewidth=2, linestyle='--', alpha=0.5)

        chp.polartext(1, 45, 'Im polar!', center=(0,0), pad=0.1, ha='center', va='center')

        plt.show()

    .. raw:: html

        <div class="fig-out-block">
            <figure>
                <img src="../../_static/documentation/example_polartext.png"
                    style="max-width:clamp(40%,300px,100%);height:auto;">
            </figure>
        </div>

    To see more examples check out the :doc:`examples section <../../examples>`.

    Methods
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. currentmodule:: cachai.gadgets

    .. automethod:: PolarText.set_polar_position
        :noindex:
    .. automethod:: PolarText.set_pad
        :noindex:
    .. automethod:: PolarText.set_radius
        :noindex:
    .. automethod:: PolarText.set_angle
        :noindex:
    .. automethod:: PolarText.set_center
        :noindex:
    
    Other Methods
        Inherited from :class:`matplotlib.text.Text`.
    """
    ax     = plt.gca()
    artist = PolarText(radius,angle,text,center,pad,**kwargs)
    ax.add_artist(artist)
    return artist