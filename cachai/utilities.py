# General imports
import os
import numpy as np
import warnings
import colorsys
import pandas as pd
from   scipy.spatial.distance import cdist
from   scipy.interpolate import interp1d
# Matplotlib imports
from   matplotlib import pyplot as plt
import matplotlib.colors as mcolors


def chsave(name='figure',png=True,png_dir='images',png_dpi=300,pdf=True,pdf_dir='images/pdf',
           pdf_dpi=200):
    """
    Saves the current matplotlib figure as :abbr:`PNG (Portable Network Graphics)` and/or
    :abbr:`PDF (Portable Document Format)`, with customizable :abbr:`dpi (dots per inch)`.

    Parameters
        name : :class:`str`
            The name of the figure. The image is saved as :samp:`"{png_dir}/{name}.png"` for PNG,
            or :samp:`"{pdf_dir}/{name}.pdf"` for PDF (default: ``"figure"``).
    
    Other Parameters
        png : :class:`bool`
            Whether to save the image as a PNG (default: ``True``).
        png_dir : :class:`str`
            Path to the directory where the PNG image is saved. If it doesn't exist, it will be
            created (default: ``"/images"``)
        png_dpi : :class:`int`
            The *dpi* of the PNG image (default: ``300``).
        pdf : :class:`bool`
            Whether to save the image as a PDF (default: ``True``).
        pdf_dir : :class:`str`
            Path to the directory where the PDF image is saved. If it doesn't exist, it will be
            created (default: ``"/images/pdf"``)
        pdf_dpi : :class:`int`
            The *dpi* of the PDF image (default: ``200``).
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: mock-block

        import cachai.utilities as chu

        plt.figure(figsize=(10,10))
        plt.scatter([1,2,3], [1,4,9], color="magenta")

        chu.chsave("my_plot")
    """
    if not png and not pdf:
        warnings.warn(
            "No image is being saved because both png and pdf are False.",
            UserWarning,
        )
        return
    if png:
        if not os.path.exists(png_dir):
            os.makedirs(png_dir)

        plt.savefig(os.path.join(png_dir,f'{name}.png'),
                    bbox_inches='tight',pad_inches=0.3,dpi=png_dpi)
    if pdf:
        if pdf_dir == 'images/pdf':
            pdf_dir = os.path.join('images','pdf')

        if not os.path.exists(pdf_dir):
            os.makedirs(pdf_dir)

        plt.savefig(os.path.join(pdf_dir,f'{name}.pdf'),
                    bbox_inches='tight',pad_inches=0.3,dpi=pdf_dpi)

def angdist(alpha,beta):
    """
    Calculates the minimal angular distance between two angles in radians.

    Parameters
        alpha : :class:`float`
            Angle in radians.
        beta : :class:`float`
            Angle in radians.
    
    Returns
        :class:`float`

    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu
        import numpy as np

        A = np.pi/4
        B = 3*np.pi/4
        
        distance = chu.angdist(A, B)

        print("Distance in radians:", distance)
        print("Distance in degrees:", np.rad2deg(distance))
    
    .. code-block:: text
        :class: out-block

        Distance in radians: 1.5707963267948966
        Distance in degrees: 90.0
    """
    diff = np.abs(alpha - beta) % (2 * np.pi)
    return np.min([diff, 2 * np.pi - diff])

def _angspace(alpha,beta,n=200):
    """:meta-private:
    Generate a linear space of angles
    """
    theta = abs(beta-alpha)
    ndots = int(theta*n/(2*np.pi))
    if ndots == 1: ndots = 2
    return np.linspace(alpha,beta,ndots)

def _optimal_grid(n,w,h):
    ''':meta-private:
    Maximize the number of positions occupied in the grid of axes
    '''
    best = None

    for cols in range(1,n+1):
        rows = (n+cols - 1) // cols

        side = min(w/cols, h/rows)
        occupied_area = n*side**2

        if best is None or occupied_area > best['occupied_area']:
            best = {
                'w'             : w,
                'h'             : h,
                'nrows'         : rows,
                'ncols'         : cols,
                'occupied_area' : occupied_area,
            }

    return best

def map_from_curve(curve=None,xlim=(-1,1),ylim=(-1,1),resolution=200):
    """
    Generates a map (2D matrix) where each point value is based on its proximity to the nearest
    point along a specified curve.

    Parameters
        curve : :class:`numpy.ndarray`
            1D array of points (x,y) defining the reference curve.
        xlim : :class:`tuple` or :class:`array-like`, optional
            x-axis boundaries of the map (default: ``(-1,1)``).
        ylim : :class:`tuple` or :class:`array-like`, optional
            y-axis boundaries of the map (default: ``(-1,1)``).
        resolution : :class:`int`, optional
            Number of grid points along each axis for the output map (default: ``200``).
    
    Returns
        :class:`numpy.ndarray` : 2D array

        or

        :class:`None` : If ``curve = None``

    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    Here we create a map around a sine curve:

    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu
        import numpy as np

        # Constructing a sine curve
        x_array = np.linspace(0,2*np.pi,500)
        y_array = np.sin(x_array)
        curve   = np.array([(x,y) for x,y in zip(x_array,y_array)])

        my_map = chu.map_from_curve(curve,xlim=(0,2*np.pi),ylim=(-1,1),resolution=5)

        print(my_map)
    
    .. code-block:: text
        :class: out-block

        [[-1.         -0.10220441  0.15430862  0.498998    0.84769539]
         [-1.         -0.77955912  0.07815631  0.498998    0.91983968]
         [-1.         -0.498998    0.00200401  0.498998    1.        ]
         [-0.91983968 -0.498998   -0.07815631  0.77955912  1.        ]
         [-0.84769539 -0.498998   -0.15430862  0.10220441  1.        ]]

    To put it in perspective, if we assigned colors to each value on the map, it would look like
    this:

    .. raw:: html

        <div class="fig-block">
            <figure>
                <img src="../../_static/documentation/example_map_from_curve.png"
                    style="max-width:clamp(45%,350px,100%);height:auto;">
            </figure>
        </div>
    """
    if curve is None: return None
    
    # Values from curve
    values = np.linspace(-1,1,len(curve))
    
    # Mesh
    x = np.linspace(*xlim, resolution)
    y = np.linspace(*ylim, resolution)
    grid_x, grid_y = np.meshgrid(x, y, indexing='xy')
    grid_points = np.column_stack((grid_x.ravel(), grid_y.ravel()))

    # Obtain the nearest point in the curve and use that value
    distances             = cdist(grid_points, curve)
    nearest_point_indexes = np.argmin(distances, axis=1)
    map_flat              = values[nearest_point_indexes]
    map_matrix            = map_flat.reshape(resolution, resolution)
    
    return map_matrix

def _get_patch_bounds(patch, ax=None):
    """:meta-private:
    Return the visible geometric bounds of a Patch in data coordinates.
    """

    if ax is None:
        ax = patch.axes

    if ax is None:
        transform = patch.get_transform()
    elif patch.axes is ax:
        transform = patch.get_transform() + ax.transData.inverted()
    else:
        transform = patch.get_patch_transform()

    bbox = patch.get_path().get_extents(transform=transform)

    return bbox.x0, bbox.x1, bbox.y0, bbox.y1

def colormapped_patch(patch,map_matrix,ax=None,cmap='coolwarm',zorder=5,alpha=1.0,
                      rasterized=False):
    """
    Applies a colormap to a patch object using a precomputed map matrix, creating a color-filled
    shape.

    Parameters
        patch : :class:`matplotlib.patches.Patch` and similar
            Matplotlib patch object to be filled with colors.
        map_matrix : :class:`numpy.ndarray`
            2D array containing color values for the mapping.
            
    Returns
        :class:`matplotlib.image.AxesImage`

    Other Parameters
        ax : :class:`matplotlib.axes.Axes`
            Axes object where the patch will be drawn (default: current axes).
        cmap : :class:`str` or :class:`matplotlib.colors.LinearSegmentedColormap`
            Matplotlib colormap to use. Default is *coolwarm*: :raw-html:`<span class="cw-cbar"></span>`
        zorder : :class:`int`
            Rendering order layer for the patch (default: ``5``).
        alpha : :class:`float`
            Transparency level of the filled patch (default: ``1.0``).
        rasterized : :class:`bool`
            Whether to rasterize the patch for better performance (default: ``False``).

    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import numpy as np
        import matplotlib.pyplot as plt
        from   matplotlib import patches
        import cachai.utilities as chu

        # Create any patch
        patch = patches.Ellipse((0.0, 0.0), 2.0, 1.5, angle=45)

        # Generate a simple gradient map
        gradient = np.linspace(-1, 1, 4900).reshape(70, 70)

        fig, ax = plt.subplots()

        ax.add_patch(patch)

        chu.colormapped_patch(patch, gradient)

        ax.set_xlim(-1.2, 1.2)
        ax.set_ylim(-1.2, 1.2)

        plt.show()

    .. raw:: html

        <div class="fig-out-block">
            <figure>
                <img src="../../_static/documentation/example_colormapped_patch.png"
                    style="max-width:clamp(40%,300px,100%);height:auto;">
            </figure>
        </div>
    """
    if ax is None: ax = plt.gca()

    xmin,xmax,ymin,ymax = _get_patch_bounds(patch)
    
    img = ax.imshow(
        map_matrix, 
        cmap=cmap, 
        extent=(xmin, xmax, ymin, ymax), 
        origin='lower',
        aspect='auto',
        clip_path=patch,
        clip_on=True,
        zorder=zorder,
        alpha=alpha,
        rasterized=rasterized,
        vmin=-1, vmax=1
    )
    return img

def equidistant(points):
    """
    Resamples points along a curve to make them equidistant while preserving the overall shape.

    The function calculates the cumulative distance along the original array and uses it to
    redistribute the points at uniform intervals along its total length. This means that the
    distance between consecutive output points is approximately the same, measured
    **along the curve** (arc length) rather than as a straight-line distance (Euclidean)
    between its endpoints.
    
    The original shape is preserved through linear interpolation.

    Parameters
        points : :class:`numpy.ndarray`
            1D array of points ``[x,y]`` defining the reference curve.
    
    Returns
        :class:`numpy.ndarray` : 2D array
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu
        import numpy as np

        # Create a non-uniform curve
        original_points = np.array([[1, 1], [43, 7], [281, 17], [1048, 32], [1842, 43]])

        # Make points equidistant
        equal_points = chu.equidistant(original_points)

        print(equal_points)
        
    .. code-block:: python
        :class: out-block

        [[   1.          1.      ]
         [ 460.794036   20.516181]
         [ 921.170818   29.519638]
         [1381.579369   36.621377]
         [1842.         43.      ]]

    Here is a plot of the points to illustrate the difference. At the top are the
    ``original_points``, and at the bottom are the ``equal_points``, after applying the
    ``equidistant`` function:

    .. raw:: html

        <div class="fig-block">
            <figure>
                <img src="../../_static/documentation/example_equidistant.png"
                    style="max-width:clamp(45%,350px,100%);height:auto;">
            </figure>
        </div>

    """
    # Cumulative distances between consecutive points
    diffs             = np.diff(points, axis=0)
    distances         = np.linalg.norm(diffs, axis=1)
    cumulative_length = np.insert(np.cumsum(distances), 0, 0)

    # Interpolation
    total_length  = cumulative_length[-1]
    new_distances = np.linspace(0, total_length, len(points))

    interp_x = interp1d(cumulative_length, points[:, 0], kind='linear')
    interp_y = interp1d(cumulative_length, points[:, 1], kind='linear')
    
    # Equidistant curve
    new_x = interp_x(new_distances)
    new_y = interp_y(new_distances)
    
    return np.column_stack((new_x, new_y))

def quadratic_bezier(t,P0,P1,P2):
    """
    Evaluates a
    `quadratic Bézier curve <https://en.wikipedia.org/wiki/B%C3%A9zier_curve#Quadratic_curves>`_
    at parameter ``t`` using three control points.

    A *quadratic Bézier* curve is defined by three control points: two endpoints (:math:`P_0`,
    :math:`P_2`) and one middle control point (:math:`P_1`). It is given by:

    .. math:: B(t) = (1-t)^2 P_0 + 2(1-t)t P_1 + t^2 P_2

    where :math:`0 \\leq t \\leq 1`.

    Parameters
        t : :class:`float`
            Parameter value between ``0.0`` and ``1.0``.
        P0 : :class:`tuple` or :class:`array-like`
            Starting control point ``(x,y)``.
        P1 : :class:`tuple` or :class:`array-like`
            Middle control point ``(x,y)``.
        P2 : :class:`tuple` or :class:`array-like`
            Ending control point ``(x,y)``.
    
    Returns
        :class:`numpy.ndarray` : point ``(x,y)``
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu
        
        # Evaluate curve at midpoint
        point = chu.quadratic_bezier(0.5, (0, 0), (1, 2), (3, 1))

        print(point)
        
    .. code-block:: python
        :class: out-block

        [1.25 1.25]
    """
    if any(p is None for p in [P0, P1, P2]): raise ValueError('Points cannot be None')
    P0, P1, P2 = map(np.array, [P0, P1, P2])
    return (1-t)**2 * P0 + 2*(1-t)*t * P1 + t**2 * P2

def cubic_bezier(t,P0,P1,P2,P3):
    """
    Evaluates a
    `cubic Bézier curve <https://en.wikipedia.org/wiki/B%C3%A9zier_curve#Higher-order_curves>`_
    at parameter ``t`` using four control points.

    A *cubic Bézier* curve is defined by four control points: two endpoints (:math:`P_0`,
    :math:`P_3`) and two middle control points (:math:`P_1`, :math:`P_2`). It is given by:

    .. math:: B(t) = (1-t)^3 P_0 + 3(1-t)^2 t P_1 + 3(1-t)t^2 P_2 + t^3 P_3

    where :math:`0 \\leq t \\leq 1`.

    Parameters
        t : :class:`float`
            Parameter value between ``0.0`` and ``1.0``.
        P0 : :class:`tuple` or :class:`array-like`
            Starting control point ``(x,y)``.
        P1 : :class:`tuple` or :class:`array-like`
            First middle control point ``(x,y)``.
        P2 : :class:`tuple` or :class:`array-like`
            Second middle point ``(x,y)``.
        P3 : :class:`tuple` or :class:`array-like`
            Ending control point ``(x,y)``.
    
    Returns
        :class:`numpy.ndarray` : point ``(x,y)``
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu
        
        # Evaluate curve at midpoint
        point = chu.cubic_bezier(0.5, (0, 0), (1, 2), (3, 1), (5,4))

        print(point)
        
    .. code-block:: python
        :class: out-block

        [2.125 1.625]
    """
    if any(p is None for p in [P0, P1, P2, P3]): raise ValueError('Points cannot be None')
    P0, P1, P2, P3 = map(np.array, [P0, P1, P2, P3])
    return (1-t)**3 * P0 + 3*(1-t)**2*t * P1 + 3*(1-t)*t**2 * P2 + t**3 * P3

def get_bezier_curve(points,ti=0.0,tf=1.0,n=20):
    """
    Generates a sequence of points along a
    `Bézier curve <https://en.wikipedia.org/wiki/B%C3%A9zier_curve>`_.

    Parameters
        points : :class:`list` or :class:`array-like`
            List containing the control points. The control points must be :class:`tuple-like` as
            ``(x,y)``. For quadratic Bézier curve 3 points are needed, for
            cubic Bézier curve 4 points are needed.
        ti : :class:`float`
            Initial parameter ``t``. Must be greater than or equal to ``0.0``, and lower than
            ``tf`` (default: ``0.0``).
        tf : :class:`float`
            Final parameter ``t``. Must be less than or equal to 1, and greater than ``ti``
            (default: ``1.0``).
        n : :class:`int`
            Number of points to generate along the curve (default: ``20``).
    
    Returns
        :class:`numpy.ndarray` : 1D array of points ``(x,y)``
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    If **3 points** are given, a *quadratic Bézier* curve will be created, as in the example:

    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu

        curve = chu.get_bezier_curve([(0, 0), (2, 3), (4, 1)], n=50)

        print(curve)
        
    .. code-block:: python
        :class: out-block

        [[0.         0.        ]
        [0.08163265 0.12036651]
        [0.16326531 0.2365681 ]
        [0.24489796 0.34860475]
        ...
        [3.75510204 1.22615577]
        [3.83673469 1.15493544]
        [3.91836735 1.07955019]
        [4.         1.        ]]

    Here, ``n = 50`` indicates that the curve will be drawn using 50 points: the more points there
    are, the smoother the curve.
    
    The following plot shows the previous curve plotted. The black line is the curve, purple points
    are the start and end points, and the cyan point is the middle control point.

    .. raw:: html

        <div class="fig-block">
            <figure>
                <img src="../../_static/documentation/example_quadratic_bezier.png"
                    style="max-width:clamp(45%,350px,100%);height:auto;">
            </figure>
        </div>

    Now, if **4 points** are given, you will get a *cubic Bézier* curve:

    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu

        curve = chu.get_bezier_curve([(0, 1.5), (1, 3), (2, 0), (4, 2.5)], n=50)

        print(curve)
        
    .. code-block:: python
        :class: out-block

        [[0.         1.5       ]
        [0.06123299 1.58629908]
        [0.12251698 1.66186283]
        [0.18390297 1.72720125]
        ...
        [3.64366888 2.10037059]
        [3.76003196 2.22068611]
        [3.878792   2.35372591]
        [4.         2.5       ]]

    Now the plot. It's the same as the previous one, but now there are two middle control points.

    .. raw:: html

        <div class="fig-block">
            <figure>
                <img src="../../_static/documentation/example_cubic_bezier.png"
                    style="max-width:clamp(45%,350px,100%);height:auto;">
            </figure>
        </div>

    """
    if any(p is None for p in points): raise ValueError('Points cannot be None')
    if not (0 <= ti <= tf <= 1): raise ValueError("ti and tf must satisfy 0 <= ti <= tf <= 1")
    t_values = np.linspace(ti, tf, n)
    if len(points) == 3:
        P0, P1, P2 = map(np.array, points)
        return np.array([quadratic_bezier(t, P0, P1, P2) for t in t_values])
    elif len(points) == 4:
        P0, P1, P2, P3 = map(np.array, points)
        return np.array([cubic_bezier(t, P0, P1, P2, P3) for t in t_values])
    else:
        raise ValueError(f'Expected 3 or 4 points for Bézier curve, got {len(points)} points')

def minmax(input_data,exclude=[],ranges={}):
    '''
    Normalize columns using
    `min-max scaling <https://en.wikipedia.org/wiki/Feature_scaling#Rescaling_(min-max_normalization)>`_.

    This function rescales each feature independently by mapping its minimum and maximum values to a
    specified range. By default, all features are normalized to the interval [0, 1]. Custom ranges
    can be defined for individual features, and selected columns can be excluded from normalization.

    Parameters
        input_data : :class:`numpy.ndarray`, :class:`pandas.DataFrame` or :class:`astropy.table.Table`
            Input data to normalize. Must contain two-dimensional tabular data, with rows
            representing observations and columns representing features. The input must be
            convertible to floating-point values.
        exclude : :class:`list` or :class:`array-like`, optional
            Column names (for DataFrames and Astropy Tables) or column indices to exclude (starting
            from zero). Excluded columns are omitted from the output.
            Default is empty ``[]``.
        ranges : :class:`dict`, optional
            Dictionary mapping column names or indices to ``(low, high)`` tuples defining custom
            normalization ranges. Unspecified columns are normalized to ``[0, 1]``. Descending
            ranges are allowed.
            Default is empty ``{}``.
    
    Returns
        :class:`pandas.DataFrame` : DataFrame containing the normalized columns in their original
        order, with excluded columns removed. Original column names are preserved when available.
        NumPy arrays receive generic names (``col_01``, ``col_02``, etc.).

    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    First, we read our data. Let's say we have a table with columns :class:`A`, :class:`B`,
    :class:`C`, :class:`D` and :class:`E`:

    .. code-block:: python
        :class: in-block

        import pandas as pd
        import cachai.utilities as chu

        data = pd.read_csv('your_path/your_file.csv')
        
        print(data)

    .. code-block:: python
        :class: out-block

            A   B           C           D       E
        0   70  4.578245    3.628275    -0.71   0.265957
        1   108 1.832429    5.292368    0.21    -0.118633
        2   173 3.546188    2.808820    -1.35   0.270000

    Now we'll use ``minmax()``. In this example, we'll exclude column :class:`A`, normalize column
    :class:`B` inversely, and normalize column :class:`D` between :math:`0.3` and :math:`0.8`:

    .. code-block:: python
        :class: in-block

        normalized = chu.minmax(data, exclude=['A'], ranges={'B': (1.0, 0.0), 'D': (0.3, 0.8)})

        print(normalized)
        
    .. code-block:: python
        :class: out-block

            B           C           D           E
        0   0.000000    0.329954    0.505128    0.989597
        1   1.000000    1.000000    0.800000    0.000000
        2   0.375866    0.000000    0.300000    1.000000
    '''

    # Identify input type and retrieve column names
    if type(input_data).__name__ == 'DataFrame': # Pandas support
        names = input_data.columns.tolist()
        data  = input_data

    elif type(input_data).__name__ == 'Table': # Astropy support
        names = input_data.colnames
        data  = input_data
    
    elif type(input_data).__name__ == 'ndarray': # Numpy support
        if input_data.ndim != 2:
            raise ValueError("input_data must be a two-dimensional array.")
        names = [f'col_{i + 1:02d}' for i in range(input_data.shape[1])]
        data  = input_data

    else:
        raise TypeError("input_data must be a numpy.ndarray, pandas.DataFrame "
                        "or astropy.table.Table.")

    # Normalize exclude to a list
    exclude = [] if exclude is None else list(exclude)

    # Convert excluded column names and indices to integer indices
    excluded_indices = set()

    for col in exclude:
        if isinstance(col, (int, np.integer)) and not isinstance(col, (bool, np.bool_)):
            if not 0 <= col < len(names):
                raise IndexError(f"Column index {col} is out of range.")

            excluded_indices.add(int(col))

        elif type(data).__name__ in ('DataFrame','Table') and col in names:
            excluded_indices.add(names.index(col))

        else:
            raise TypeError(
                f'Invalid excluded column {col!r}. Use valid column names or integer indices.'
            )

    n_original       = len(names)
    original_indices = list(range(n_original))

    # Select columns and preserve their original order.
    keep_indices     = [i for i in range(n_original) if i not in excluded_indices]
    original_indices = [original_indices[i] for i in keep_indices]
    names            = [names[i] for i in keep_indices]
    

    if type(input_data).__name__ == 'DataFrame':
        data = data.iloc[:,keep_indices].to_numpy()

    elif type(input_data).__name__ == 'Table':
        data = data[names].to_pandas().to_numpy()

    else:
        data = data[:,keep_indices]

    # Transpose once so each row represents a feature.
    data = data.T.astype(float, copy=True)

    # Resolve ranges keys to integer indices.
    feature_ranges = {}

    for col, value in ranges.items():
        if isinstance(col, (int, np.integer)) and not isinstance(col, (bool, np.bool_)):
            if not 0 <= col < n_original:
                raise IndexError(f'Column index {col} is out of range.')

            if col not in original_indices:
                raise KeyError(f'Column index {col} was excluded.')

            idx = original_indices.index(int(col))

        elif type(input_data).__name__ == 'ndarray' and isinstance(col, str):
            # Numpy arrays do not retain their original column names
            raise TypeError('Column names cannot be used with numpy.ndarray input.')

        elif col in names:
            idx = names.index(col)

        else:
            raise KeyError(f'Column {col!r} not found in the remaining columns.')

        low, high = value

        if low == high:
            raise ValueError(f'Invalid range for column {col!r}: ({low}, {high}).')

        feature_ranges[idx] = (low, high)

    # Apply min-max normalization
    for i, col in enumerate(data):
        low, high = feature_ranges.get(i, (0, 1))

        col_min = np.min(col)
        col_range = np.ptp(col)

        if col_range == 0:
            data[i] = low
        else:
            data[i] = ((col - col_min)/col_range)*(high - low) + low

    return pd.DataFrame(data.T, columns=names)
    
def validate_kwargs(keys,allowed_keys,aliases={}):
    """
    Validates that given keyword arguments are within the allowed set of parameters.
    
    Parameters
        keys : :class:`list` or :class:`array-like`
            A list with the name of the key arguments you want to validate.
        allowed_keys : :class:`list` or :class:`array-like`
            A list with the name of the valid arguments.
        aliases : :class:`dict`, optional
            A python dictionary with alternative aliases for the key arguments (default: Empty ``{}``).

    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu

        user_given_kwargs = {'name': 'Agustina', 'favorite_artist': 'Chappell Roan'}

        allowed_params  = ['name', 'age', 'favorite_color']
        aliases         = {'favorite_color': 'favc'}

        chu.validate_kwargs(user_given_kwargs.keys(), allowed_params, aliases)
    
    .. code-block:: python-console
        :class: out-block

        ---------------------------------------------------------------------------
        Traceback (most recent call last):
            line 8
        KeyError: 'Invalid argument "favorite_artist". Allowed arguments are: name, age, favorite_color / favc.'
    """
    for key in keys:
        if key not in allowed_keys:
            raise KeyError(
            f'Invalid argument "{key}". Allowed arguments are: '
            f'{kwargs_as_string(allowed_keys,aliases)}.'
            )

def kwargs_as_string(keys,aliases={}):
    """
    Formats keyword argument names as a readable string separated by ``,``, with optional aliases.

    Parameters
        keys : :class:`list` or :class:`array-like`
            A list with the name of the key arguments you want to format as string.
        aliases : :class:`dict`, optional
            A python dictionary with alternative aliases for the key arguments (default: Empty ``{}``).
    
    Returns
        :class:`str`

    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu

        params  = {'name': 'Fabian', 'age': 21, 'favorite_color': 'blue'}
        aliases = {'favorite_color': 'favc'}

        my_kwargs = chu.kwargs_as_string(params.keys(), aliases)
        
        print(f"The arguments of my function are {my_kwargs}.")
    
    .. code-block:: text
        :class: out-block
        
        "The arguments of my function are name, age, favorite_color / favc."
    """
    if not isinstance(keys,list): keys = list(keys)
    for i,key in enumerate(keys):
        if key in aliases.keys(): keys[i] = f'{key} / {aliases[key]}'
    return ', '.join(keys)

def mod_color(color,light=1.0,sat=1.0,alpha=1.0,alpha_bg='white'):
    """
    Applies multiple color modifications (lightness, saturation, transparency) to any valid
    Matplotlib color specification. The input is converted to an ``(r, g, b)`` tuple of floats in the
    range ``[0, 1]``, using ``matplotlib.colors.to_rgb()``.
    
    Parameters
        color : Any valid Matplotlib color specification
            See `Matplotlib colors <https://matplotlib.org/stable/users/explain/colors/colors.html#colors-def>`_.
        light : :class:`float`
            Lightness factor. ``1.0`` (default) means no change.
        sat : :class:`float`
            Saturation factor. ``1.0`` (default) means no change.
        alpha : :class:`float`
            Transparency level, from ``0.0`` to ``1.0`` (default).
        alpha_bg : Any valid Matplotlib color specification
            Background color. Since transparency isn't actually achieved, a background color is set.
            The color is combined with the background color (default: :raw-html:`<span class="cs" style="--bg:white"></span>` :class:`"white"`).
    
    Returns
        :class:`str` : HEX color
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu
        import matplotlib.colors as mcolors

        my_color = "violet"

        # Make it 50% darker, saturate to 150% and set the transparency to 30%
        new_color = chu.mod_color(my_color, light=0.5, sat=1.5, alpha=0.3)

        print("My color  :", mcolors.to_hex(my_color))
        print("New color :", new_color)
    
    .. raw:: html

        <div class="out-block highlight-text notranslate">
        <div class="highlight">
            <pre style="margin:0; line-height:1.4;">My color  : <span class="cs" style="--bg:#ee82ee"></span> #ee82ee<br>New color : <span class="cs" style="--bg:#dac2da"></span> #dac2da</pre>
        </div>
        </div>
    """
    new_color = mcolors.to_rgb(color)
    # Light
    if light > 1:
        new_color = brighter_color(new_color,factor=light-1)
    elif light < 1:
        new_color = darker_color(new_color,factor=1-light)
    # Saturation
    new_color = saturate_color(new_color,factor=sat)
    # Alpgha
    new_color = alpha_color(new_color,alpha=alpha,bg=alpha_bg)
    return mcolors.to_hex(new_color)

def brighter_color(color,factor=0.0):
    """
    Increases the brightness of any valid Matplotlib color specification by a specified factor.
    The input is converted to an ``(r, g, b)`` tuple of floats in the range ``[0, 1]``, using
    ``matplotlib.colors.to_rgb()``.
    
    Parameters
        color : Any valid Matplotlib color specification
            See `Matplotlib colors <https://matplotlib.org/stable/users/explain/colors/colors.html#colors-def>`_.
        factor : :class:`float`
            Brightness factor. ``0.0`` (default) means no change.
    
    Returns
        :class:`str` : HEX color
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu
        import matplotlib.colors as mcolors

        my_color = "violet"

        # Make it 50% brighter
        new_color = chu.brighter_color(my_color, factor=0.5)

        print("My color  :", mcolors.to_hex(my_color))
        print("New color :", new_color)

    .. raw:: html

        <div class="out-block highlight-text notranslate">
        <div class="highlight">
            <pre style="margin:0; line-height:1.4;">My color  : <span class="cs" style="--bg:#ee82ee"></span> #ee82ee<br>New color : <span class="cs" style="--bg:#f6c0f6"></span> #f6c0f6</pre>
        </div>
        </div>
    """
    r,g,b = mcolors.to_rgb(color)
    factor = max(0, factor)
    r = min(1, r + (1-r)*factor)
    g = min(1, g + (1-g)*factor)
    b = min(1, b + (1-b)*factor)
    return mcolors.to_hex((r,g,b))

def darker_color(color,factor=0.0):
    """
    Decreases the brightness of any valid Matplotlib color specification by a specified factor.
    The input is converted to an ``(r, g, b)`` tuple of floats in the range ``[0, 1]``, using
    ``matplotlib.colors.to_rgb()``.
    
    Parameters
        color : Any valid Matplotlib color specification
            See `Matplotlib colors <https://matplotlib.org/stable/users/explain/colors/colors.html#colors-def>`_.
        factor : :class:`float`
            Darkness factor. ``0.0`` (default) means no change.
    
    Returns
        :class:`str` : HEX color
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu
        import matplotlib.colors as mcolors

        my_color = "violet"

        # Make it 50% darker
        new_color = chu.darker_color(my_color, factor=0.5)

        print("My color  :", mcolors.to_hex(my_color))
        print("New color :", new_color)
    
    .. raw:: html

        <div class="out-block highlight-text notranslate">
        <div class="highlight">
            <pre style="margin:0; line-height:1.4;">My color  : <span class="cs" style="--bg:#ee82ee"></span> #ee82ee<br>New color : <span class="cs" style="--bg:#774177"></span> #774177</pre>
        </div>
        </div>
    """
    r,g,b = mcolors.to_rgb(color)
    factor = 1 - (max(0,factor))
    r = max(0, r*factor)
    g = max(0, g*factor)
    b = max(0, b*factor)
    return mcolors.to_hex((r,g,b))

def saturate_color(color,factor=1.0):
    """
    Adjusts the saturation level of any valid Matplotlib color specification by a specified factor.
    The input is converted to an ``(r, g, b)`` tuple of floats in the range ``[0, 1]``, using
    ``matplotlib.colors.to_rgb()``.
    
    Parameters
        color : Any valid Matplotlib color specification
            See `Matplotlib colors <https://matplotlib.org/stable/users/explain/colors/colors.html#colors-def>`_.
        factor : :class:`float`
            Saturation factor. ``1.0`` (default) means no change.
    
    Returns
        :class:`str` : HEX color
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu
        import matplotlib.colors as mcolors

        my_color = "violet"

        # Saturate to 150%
        new_color = chu.saturate_color(my_color, factor=1.5)

        print("My color  :", mcolors.to_hex(my_color))
        print("New color :", new_color)

    .. raw:: html

        <div class="out-block highlight-text notranslate">
        <div class="highlight">
            <pre style="margin:0; line-height:1.4;">My color  : <span class="cs" style="--bg:#ee82ee"></span> #ee82ee<br>New color : <span class="cs" style="--bg:#ff71ff"></span> #ff71ff</pre>
        </div>
        </div>
    """
    r,g,b = mcolors.to_rgb(color)
    h,l,s = colorsys.rgb_to_hls(r,g,b)
    s_new = max(0, min(1,s*factor))
    r,g,b = colorsys.hls_to_rgb(h,l,s_new)
    return mcolors.to_hex((r,g,b))

def alpha_color(color,alpha=1.0,bg='white'):
    """
    Simulates transparency by blending any valid Matplotlib color specification with a background
    color.
    
    Parameters
        color : Any valid Matplotlib color specification
            See `Matplotlib colors <https://matplotlib.org/stable/users/explain/colors/colors.html#colors-def>`_.
        alpha : :class:`float`
            Transparency level, from ``0.0`` to ``1.0`` (default)).
        bg : Any valid Matplotlib color specification
            Background color. Since transparency isn't actually achieved, a background color is set.
            The color is combined with the background color (default: :raw-html:`<span class="cs" style="--bg:white"></span>` :class:`"white"`).
    
    Returns
        :class:`str` : HEX color
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu
        import matplotlib.colors as mcolors

        my_color = "violet"

        # Set the transparency to 30%
        new_color = chu.alpha_color(my_color, alpha=0.3)

        print("My color  :", mcolors.to_hex(my_color))
        print("New color :", new_color)
    
    .. raw:: html

        <div class="out-block highlight-text notranslate">
        <div class="highlight">
            <pre style="margin:0; line-height:1.4;">My color  : <span class="cs" style="--bg:#ee82ee"></span> #ee82ee<br>New color : <span class="cs" style="--bg:#fadafa"></span> #fadafa</pre>
        </div>
        </div>
    """
    r,g,b = mcolors.to_rgb(color)
    bg_r,bg_g,bg_b = mcolors.to_rgb(bg)
    factor = max(0, min(1, alpha))
    r_result = (r*factor) + (bg_r*(1-factor))
    g_result = (g*factor) + (bg_g*(1-factor))
    b_result = (b*factor) + (bg_b*(1-factor))
    return mcolors.to_hex((r_result,g_result,b_result))

# f-string pre-defined colors
_fstr_colors = {'white':255,'black':232,'light_gray':245,'dark_gray':237,'gold':220,
               'red':196,'blue':21,'green':118,'magenta':165,'mint':87,'orange':208}

def ansi_to_hex(n):
    """
    Converts an ANSI 256-color code into its corresponding HEX color.
    
    Uses the standard xterm 256-color palette. The first 16 colors (0-15) may vary depending on the
    terminal emulator configuration, while colors 16-255 follow the standard xterm RGB color
    definitions.
    
    Parameters
        n : :class:`int`
            ANSI 256-color code (between 0 and 255).
    
    Returns
        :class:`str` : HEX color
    """
    if not 0 <= n <= 255:
        raise ValueError('ANSI color code must be between 0 and 255')

    # Standard 16 colors (xterm palette)
    basic = [
        '#000000', '#800000', '#008000', '#808000',
        '#000080', '#800080', '#008080', '#c0c0c0',
        '#808080', '#ff0000', '#00ff00', '#ffff00',
        '#0000ff', '#ff00ff', '#00ffff', '#ffffff'
    ]

    if n < 16:
        return basic[n]

    # 6x6x6 RGB color cube
    if n < 232:
        n -= 16
        levels = [0, 95, 135, 175, 215, 255]
        r = levels[n // 36]
        g = levels[(n % 36) // 6]
        b = levels[n % 6]

    # Grayscale ramp
    else:
        r = g = b = 8 + (n - 232) * 10

    return f'#{r:02x}{g:02x}{b:02x}'

def strcol(string,c='white'):
    """
    Applies ANSI color codes to a string (only work in terminal/output cells).
    
    Parameters
        string : :class:`str`
            The string to be colored.
        c : :class:`str` or :class:`int`
            Color to color the string with. This can be a number from the ANSI 8-bit color codes
            (between 0 and 255) or a string of one of the predefined colors:
            
            - :raw-html:`<span class="cs" style="--bg:white"></span>` :class:`"white"`
            - :raw-html:`<span class="cs" style="--bg:black"></span>` :class:`"black"`
            - :raw-html:`<span class="cs" style="--bg:#909090"></span>` :class:`"light_gray"`
            - :raw-html:`<span class="cs" style="--bg:#373737"></span>` :class:`"dark_gray"`
            - :raw-html:`<span class="cs" style="--bg:#ffcc00"></span>` :class:`"gold"`
            - :raw-html:`<span class="cs" style="--bg:#ff0000"></span>` :class:`"red"`
            - :raw-html:`<span class="cs" style="--bg:#0000ff"></span>` :class:`"blue"`
            - :raw-html:`<span class="cs" style="--bg:#66ff00"></span>` :class:`"green"`
            - :raw-html:`<span class="cs" style="--bg:#cc00ff"></span>` :class:`"magenta"`
            - :raw-html:`<span class="cs" style="--bg:#33ffff"></span>` :class:`"mint"`
            - :raw-html:`<span class="cs" style="--bg:#ff6600"></span>` :class:`"orange"`

            Default is :raw-html:`<span class="cs" style="--bg:white"></span>` :class:`"white"`.
    
    Returns
        :class:`str`
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu

        print(chu.strcol("Magenta text", c="magenta"))

    .. raw:: html

        <div class="out-block highlight-text notranslate">
        <div class="highlight">
            <pre><span style="color:#d700ff;font-size:12px">Magenta text</span></pre>
        </div>
        </div>
    """
    if isinstance(c,int):
        if (c >= 0) and (c <= 255): return f'\033[38;5;{c}m{string}\033[0m'
        else: return string
    else:
        if c not in _fstr_colors: return string
        return f'\033[38;5;{_fstr_colors[c]}m{string}\033[0m'

def strcol_palette(return_dict=False):
    """
    Displays a visual palette of all available ANSI 256-color codes for terminal text coloring.

    Parameters
        return_dict : :class:`bool`
            Whether or not to return the dictionary containing the translation of ANSI colors to
            HEX (default: ``False``).

    Returns
        :class:`dict`
    
    Examples
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    .. code-block:: python
        :class: in-block

        import cachai.utilities as chu

        chu.strcol_palette()

    .. raw:: html

        <div class="out-block highlight-text notranslate">
        <div class="highlight">
        <pre>
        <span style="color:#000000">■</span> 0    <span style="color:#000000">■</span> 16   \
        <span style="margin-left:-8ch;color:#0087d7">■</span> 32   <span style="color:#00ff87">■</span> 48   \
        <span style="margin-left:-8ch;color:#5f8700">■</span> 64   <span style="color:#5fd7d7">■</span> 80   \
        <span style="margin-left:-8ch;color:#875f87">■</span> 96   <span style="color:#87d700">■</span> 112  \
        <span style="margin-left:-8ch;color:#af00d7">■</span> 128  <span style="color:#afaf87">■</span> 144  \
        <span style="margin-left:-8ch;color:#d70000">■</span> 160  <span style="color:#d787d7">■</span> 176  \
        <span style="margin-left:-8ch;color:#d7ff87">■</span> 192  <span style="color:#ff8700">■</span> 208  \
        <span style="margin-left:-8ch;color:#ffd7d7">■</span> 224  <span style="color:#585858">■</span> 240
        <span style="color:#800000">■</span> 1    <span style="color:#00005f">■</span> 17   \
        <span style="margin-left:-8ch;color:#0087ff">■</span> 33   <span style="color:#00ffaf">■</span> 49   \
        <span style="margin-left:-8ch;color:#5f875f">■</span> 65   <span style="color:#5fd7ff">■</span> 81   \
        <span style="margin-left:-8ch;color:#875faf">■</span> 97   <span style="color:#87d75f">■</span> 113  \
        <span style="margin-left:-8ch;color:#af00ff">■</span> 129  <span style="color:#afafaf">■</span> 145  \
        <span style="margin-left:-8ch;color:#d7005f">■</span> 161  <span style="color:#d787ff">■</span> 177  \
        <span style="margin-left:-8ch;color:#d7ffaf">■</span> 193  <span style="color:#ff875f">■</span> 209  \
        <span style="margin-left:-8ch;color:#ffd7ff">■</span> 225  <span style="color:#626262">■</span> 241
        <span style="color:#008000">■</span> 2    <span style="color:#000087">■</span> 18   \
        <span style="margin-left:-8ch;color:#00af00">■</span> 34   <span style="color:#00ffd7">■</span> 50   \
        <span style="margin-left:-8ch;color:#5f8787">■</span> 66   <span style="color:#5fff00">■</span> 82   \
        <span style="margin-left:-8ch;color:#875fd7">■</span> 98   <span style="color:#87d787">■</span> 114  \
        <span style="margin-left:-8ch;color:#af5f00">■</span> 130  <span style="color:#afafd7">■</span> 146  \
        <span style="margin-left:-8ch;color:#d70087">■</span> 162  <span style="color:#d7af00">■</span> 178  \
        <span style="margin-left:-8ch;color:#d7ffd7">■</span> 194  <span style="color:#ff8787">■</span> 210  \
        <span style="margin-left:-8ch;color:#ffff00">■</span> 226  <span style="color:#6c6c6c">■</span> 242
        <span style="color:#808000">■</span> 3    <span style="color:#0000af">■</span> 19   \
        <span style="margin-left:-8ch;color:#00af5f">■</span> 35   <span style="color:#00ffff">■</span> 51   \
        <span style="margin-left:-8ch;color:#5f87af">■</span> 67   <span style="color:#5fff5f">■</span> 83   \
        <span style="margin-left:-8ch;color:#875fff">■</span> 99   <span style="color:#87d7af">■</span> 115  \
        <span style="margin-left:-8ch;color:#af5f5f">■</span> 131  <span style="color:#afafff">■</span> 147  \
        <span style="margin-left:-8ch;color:#d700af">■</span> 163  <span style="color:#d7af5f">■</span> 179  \
        <span style="margin-left:-8ch;color:#d7ffff">■</span> 195  <span style="color:#ff87af">■</span> 211  \
        <span style="margin-left:-8ch;color:#ffff5f">■</span> 227  <span style="color:#767676">■</span> 243
        <span style="color:#000080">■</span> 4    <span style="color:#0000d7">■</span> 20   \
        <span style="margin-left:-8ch;color:#00af87">■</span> 36   <span style="color:#5f0000">■</span> 52   \
        <span style="margin-left:-8ch;color:#5f87d7">■</span> 68   <span style="color:#5fff87">■</span> 84   \
        <span style="margin-left:-8ch;color:#878700">■</span> 100  <span style="color:#87d7d7">■</span> 116  \
        <span style="margin-left:-8ch;color:#af5f87">■</span> 132  <span style="color:#afd700">■</span> 148  \
        <span style="margin-left:-8ch;color:#d700d7">■</span> 164  <span style="color:#d7af87">■</span> 180  \
        <span style="margin-left:-8ch;color:#ff0000">■</span> 196  <span style="color:#ff87d7">■</span> 212  \
        <span style="margin-left:-8ch;color:#ffff87">■</span> 228  <span style="color:#808080">■</span> 244
        <span style="color:#800080">■</span> 5    <span style="color:#0000ff">■</span> 21   \
        <span style="margin-left:-8ch;color:#00afaf">■</span> 37   <span style="color:#5f005f">■</span> 53   \
        <span style="margin-left:-8ch;color:#5f87ff">■</span> 69   <span style="color:#5fffaf">■</span> 85   \
        <span style="margin-left:-8ch;color:#87875f">■</span> 101  <span style="color:#87d7ff">■</span> 117  \
        <span style="margin-left:-8ch;color:#af5faf">■</span> 133  <span style="color:#afd75f">■</span> 149  \
        <span style="margin-left:-8ch;color:#d700ff">■</span> 165  <span style="color:#d7afaf">■</span> 181  \
        <span style="margin-left:-8ch;color:#ff005f">■</span> 197  <span style="color:#ff87ff">■</span> 213  \
        <span style="margin-left:-8ch;color:#ffffaf">■</span> 229  <span style="color:#8a8a8a">■</span> 245
        <span style="color:#008080">■</span> 6    <span style="color:#005f00">■</span> 22   \
        <span style="margin-left:-8ch;color:#00afd7">■</span> 38   <span style="color:#5f0087">■</span> 54   \
        <span style="margin-left:-8ch;color:#5faf00">■</span> 70   <span style="color:#5fffd7">■</span> 86   \
        <span style="margin-left:-8ch;color:#878787">■</span> 102  <span style="color:#87ff00">■</span> 118  \
        <span style="margin-left:-8ch;color:#af5fd7">■</span> 134  <span style="color:#afd787">■</span> 150  \
        <span style="margin-left:-8ch;color:#d75f00">■</span> 166  <span style="color:#d7afd7">■</span> 182  \
        <span style="margin-left:-8ch;color:#ff0087">■</span> 198  <span style="color:#ffaf00">■</span> 214  \
        <span style="margin-left:-8ch;color:#ffffd7">■</span> 230  <span style="color:#949494">■</span> 246
        <span style="color:#c0c0c0">■</span> 7    <span style="color:#005f5f">■</span> 23   \
        <span style="margin-left:-8ch;color:#00afff">■</span> 39   <span style="color:#5f00af">■</span> 55   \
        <span style="margin-left:-8ch;color:#5faf5f">■</span> 71   <span style="color:#5fffff">■</span> 87   \
        <span style="margin-left:-8ch;color:#8787af">■</span> 103  <span style="color:#87ff5f">■</span> 119  \
        <span style="margin-left:-8ch;color:#af5fff">■</span> 135  <span style="color:#afd7af">■</span> 151  \
        <span style="margin-left:-8ch;color:#d75f5f">■</span> 167  <span style="color:#d7afff">■</span> 183  \
        <span style="margin-left:-8ch;color:#ff00af">■</span> 199  <span style="color:#ffaf5f">■</span> 215  \
        <span style="margin-left:-8ch;color:#ffffff">■</span> 231  <span style="color:#9e9e9e">■</span> 247
        <span style="color:#808080">■</span> 8    <span style="color:#005f87">■</span> 24   \
        <span style="margin-left:-8ch;color:#00d700">■</span> 40   <span style="color:#5f00d7">■</span> 56   \
        <span style="margin-left:-8ch;color:#5faf87">■</span> 72   <span style="color:#870000">■</span> 88   \
        <span style="margin-left:-8ch;color:#8787d7">■</span> 104  <span style="color:#87ff87">■</span> 120  \
        <span style="margin-left:-8ch;color:#af8700">■</span> 136  <span style="color:#afd7d7">■</span> 152  \
        <span style="margin-left:-8ch;color:#d75f87">■</span> 168  <span style="color:#d7d700">■</span> 184  \
        <span style="margin-left:-8ch;color:#ff00d7">■</span> 200  <span style="color:#ffaf87">■</span> 216  \
        <span style="margin-left:-8ch;color:#080808">■</span> 232  <span style="color:#a8a8a8">■</span> 248
        <span style="color:#ff0000">■</span> 9    <span style="color:#005faf">■</span> 25   \
        <span style="margin-left:-8ch;color:#00d75f">■</span> 41   <span style="color:#5f00ff">■</span> 57   \
        <span style="margin-left:-8ch;color:#5fafaf">■</span> 73   <span style="color:#87005f">■</span> 89   \
        <span style="margin-left:-8ch;color:#8787ff">■</span> 105  <span style="color:#87ffaf">■</span> 121  \
        <span style="margin-left:-8ch;color:#af875f">■</span> 137  <span style="color:#afd7ff">■</span> 153  \
        <span style="margin-left:-8ch;color:#d75faf">■</span> 169  <span style="color:#d7d75f">■</span> 185  \
        <span style="margin-left:-8ch;color:#ff00ff">■</span> 201  <span style="color:#ffafaf">■</span> 217  \
        <span style="margin-left:-8ch;color:#121212">■</span> 233  <span style="color:#b2b2b2">■</span> 249
        <span style="color:#00ff00">■</span> 10   <span style="color:#005fd7">■</span> 26   \
        <span style="margin-left:-8ch;color:#00d787">■</span> 42   <span style="color:#5f5f00">■</span> 58   \
        <span style="margin-left:-8ch;color:#5fafd7">■</span> 74   <span style="color:#870087">■</span> 90   \
        <span style="margin-left:-8ch;color:#87af00">■</span> 106  <span style="color:#87ffd7">■</span> 122  \
        <span style="margin-left:-8ch;color:#af8787">■</span> 138  <span style="color:#afff00">■</span> 154  \
        <span style="margin-left:-8ch;color:#d75fd7">■</span> 170  <span style="color:#d7d787">■</span> 186  \
        <span style="margin-left:-8ch;color:#ff5f00">■</span> 202  <span style="color:#ffafd7">■</span> 218  \
        <span style="margin-left:-8ch;color:#1c1c1c">■</span> 234  <span style="color:#bcbcbc">■</span> 250
        <span style="color:#ffff00">■</span> 11   <span style="color:#005fff">■</span> 27   \
        <span style="margin-left:-8ch;color:#00d7af">■</span> 43   <span style="color:#5f5f5f">■</span> 59   \
        <span style="margin-left:-8ch;color:#5fafff">■</span> 75   <span style="color:#8700af">■</span> 91   \
        <span style="margin-left:-8ch;color:#87af5f">■</span> 107  <span style="color:#87ffff">■</span> 123  \
        <span style="margin-left:-8ch;color:#af87af">■</span> 139  <span style="color:#afff5f">■</span> 155  \
        <span style="margin-left:-8ch;color:#d75fff">■</span> 171  <span style="color:#d7d7af">■</span> 187  \
        <span style="margin-left:-8ch;color:#ff5f5f">■</span> 203  <span style="color:#ffafff">■</span> 219  \
        <span style="margin-left:-8ch;color:#262626">■</span> 235  <span style="color:#c6c6c6">■</span> 251
        <span style="color:#0000ff">■</span> 12   <span style="color:#008700">■</span> 28   \
        <span style="margin-left:-8ch;color:#00d7d7">■</span> 44   <span style="color:#5f5f87">■</span> 60   \
        <span style="margin-left:-8ch;color:#5fd700">■</span> 76   <span style="color:#8700d7">■</span> 92   \
        <span style="margin-left:-8ch;color:#87af87">■</span> 108  <span style="color:#af0000">■</span> 124  \
        <span style="margin-left:-8ch;color:#af87d7">■</span> 140  <span style="color:#afff87">■</span> 156  \
        <span style="margin-left:-8ch;color:#d78700">■</span> 172  <span style="color:#d7d7d7">■</span> 188  \
        <span style="margin-left:-8ch;color:#ff5f87">■</span> 204  <span style="color:#ffd700">■</span> 220  \
        <span style="margin-left:-8ch;color:#303030">■</span> 236  <span style="color:#d0d0d0">■</span> 252
        <span style="color:#ff00ff">■</span> 13   <span style="color:#00875f">■</span> 29   \
        <span style="margin-left:-8ch;color:#00d7ff">■</span> 45   <span style="color:#5f5faf">■</span> 61   \
        <span style="margin-left:-8ch;color:#5fd75f">■</span> 77   <span style="color:#8700ff">■</span> 93   \
        <span style="margin-left:-8ch;color:#87afaf">■</span> 109  <span style="color:#af005f">■</span> 125  \
        <span style="margin-left:-8ch;color:#af87ff">■</span> 141  <span style="color:#afffaf">■</span> 157  \
        <span style="margin-left:-8ch;color:#d7875f">■</span> 173  <span style="color:#d7d7ff">■</span> 189  \
        <span style="margin-left:-8ch;color:#ff5faf">■</span> 205  <span style="color:#ffd75f">■</span> 221  \
        <span style="margin-left:-8ch;color:#3a3a3a">■</span> 237  <span style="color:#dadada">■</span> 253
        <span style="color:#00ffff">■</span> 14   <span style="color:#008787">■</span> 30   \
        <span style="margin-left:-8ch;color:#00ff00">■</span> 46   <span style="color:#5f5fd7">■</span> 62   \
        <span style="margin-left:-8ch;color:#5fd787">■</span> 78   <span style="color:#875f00">■</span> 94   \
        <span style="margin-left:-8ch;color:#87afd7">■</span> 110  <span style="color:#af0087">■</span> 126  \
        <span style="margin-left:-8ch;color:#afaf00">■</span> 142  <span style="color:#afffd7">■</span> 158  \
        <span style="margin-left:-8ch;color:#d78787">■</span> 174  <span style="color:#d7ff00">■</span> 190  \
        <span style="margin-left:-8ch;color:#ff5fd7">■</span> 206  <span style="color:#ffd787">■</span> 222  \
        <span style="margin-left:-8ch;color:#444444">■</span> 238  <span style="color:#e4e4e4">■</span> 254
        <span style="color:#ffffff">■</span> 15   <span style="color:#0087af">■</span> 31   \
        <span style="margin-left:-8ch;color:#00ff5f">■</span> 47   <span style="color:#5f5fff">■</span> 63   \
        <span style="margin-left:-8ch;color:#5fd7af">■</span> 79   <span style="color:#875f5f">■</span> 95   \
        <span style="margin-left:-8ch;color:#87afff">■</span> 111  <span style="color:#af00af">■</span> 127  \
        <span style="margin-left:-8ch;color:#afaf5f">■</span> 143  <span style="color:#afffff">■</span> 159  \
        <span style="margin-left:-8ch;color:#d787af">■</span> 175  <span style="color:#d7ff5f">■</span> 191  \
        <span style="margin-left:-8ch;color:#ff5fff">■</span> 207  <span style="color:#ffd7af">■</span> 223  \
        <span style="margin-left:-8ch;color:#4e4e4e">■</span> 239  <span style="color:#eeeeee">■</span> 255
        </pre>
        </div>
        </div>
    """
    colors = {}
    for i in range(16):
        for j in range(16):
            n = i+j*16
            colors[n] = ansi_to_hex(n)
            print(strcol('■',c=n) + f' {str(n):<3.3}  ',end='')
        print()
    
    if return_dict: return dict(sorted(colors.items()))



#⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⡠⣄⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
#⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⡼⠺⠉⠀⠉⠓⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
#⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⠀⠀⠀⠀⠀⠀⠘⡆⠀⠀⠀⠀⠀⠀wahoo⠀⠀⠀⠀
#⠀⠀⢀⣀⣀⠀⠀⠀⠀⠀⢸⠀⡐⣊⠁⢲⠊⢑⡇⠀⠀⠀⠀⠀⠀⡀⣀⠀⠀
#⢠⡼⢄⠜⢚⢢⠀⠀⠀⠀⣾⣿⠡⡀⢀⠐⠂⣰⡆⠀⠀⠀⠀⢠⠚⠺⡡⢓⡄
#⢠⠱⠼⠒⠊⠸⣄⠀⠀⠀⢜⠗⢀⠔⠉⠉⠉⠀⢙⣖⠆⠀⢀⠜⠈⠖⠣⢞⠆
#⠀⠉⠲⡀⠀⠀⠀⠑⢄⠀⠀⢹⢸⠀⠀⠀⠀⢀⡬⠟⡠⠖⠁⠀⠀⢀⡜⠁⠀
#⠀⠀⠀⠑⣄⠀⠀⠀⠀⠑⡖⣼⠤⠵⢦⡀⠒⢧⡒⠛⢤⡀⠀⠀⣠⠎⠀⠀⠀
#⠀⠀⠀⠀⠈⠳⣄⠀⠀⡰⠁⠈⢆⠀⡆⠈⠦⢣⠇⠀⠀⠑⡤⠞⠁⠀⠀⠀⠀
#⠀⠀⠀⠀⠀⠀⠀⢱⠊⠀⠀⠀⠸⠀⠀⠀⠀⠀⢧⠀⢀⡠⠃⠀⠀⠀⠀⠀⠀
#⠀⠀⠀⠀⠀⠀⠀⠀⠉⡲⠒⠂⠀⠀⠀⠀⠀⠀⠙⢮⡁⠀⠀⠀⠀⠀⠀⠀⠀
#⠀⠀⠀⠀⠀⠀⠀⠀⡔⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠱⡀⠀⠀⠀⠀⠀⠀⠀
#⠀⠀⠀⠀⠀⠀⠀⡸⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢣⠀⠀⠀⠀⠀⠀⠀
#⠀⠀⠀⠀⠀⠀⡧⠄⠒⠒⠊⠭⠭⠤⠤⠧⠄⠙⠓⠒⡼⠀⠀⠀⠀⠀⠀⠀