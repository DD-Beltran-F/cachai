# General imports
import numpy as np
import cachai.utilities as chu
import seaborn as sns
# Matplotlib imports
import matplotlib.pyplot as plt
from   matplotlib.patches import Polygon as mtpl_Polygon
from   matplotlib.lines import Line2D as mtpl_Line
import matplotlib.colors as mtpl_colors

# features = {'feature':value}
# value goes from 0.0 to 1.0
# colors = {'feature':color}

# Defaults state and style of cat faces
default_values = {
    'eyebrow_h' : 0.4,
    'eyebrow_i' : 0.5,
    'eye_size'  : 0.5,
    'gaze'      : 0.5,
    'nose'      : 0.36,
    'muzzle'    : 0.5,
    'tongue'    : 0.0,
    'cheeks'    : 0.5,
    'chin'      : 0.3,
    'whiskers'  : 0.1,
    'ears'      : 0.0,
    'color'     : None,
}
default_colors = {
    'head'     : '#ffc022',
    'ear'      : '#f5c4e1',
    'nose'     : '#e897c4',
    'eye'      : '#ffffff',
    'pupil'    : '#333333',
    'eyebrow'  : '#ff9b31',
    'whiskers' : '#000000',
    'tongue'   : '#f7b799',
    'muzzle'   : '#000000',
}

class MichinoffFace():
    def __init__(self,features,**kwargs):
        """
        Initialize a MichinoffFace instance.
        """
        # Features error handling
        self._validate_features(features)

        if '_plot' not in kwargs.keys():
            kwargs['_plot'] = True

        # Initialize parameters
        self.__dict__.update(kwargs)

        temp_colors_keys = self.colors.keys()

        # Colors error handling
        for k,v in self.colors.items(): self._validate_color(k,v)

        self.colors = {
            name: self.colors.get(name, default)
            for name, default in default_colors.items()
        }
        self.__dict__.update({
            name: features.get(name, default)
            for name, default in default_values.items()
        })
        if self.color is not None:
            if 'head' not in temp_colors_keys:
                self.colors['head'] = mtpl_colors.to_hex(self.color)
            if 'eyebrow' not in temp_colors_keys:
                self.colors['eyebrow'] = mtpl_colors.to_hex(
                    chu.darker_color(mtpl_colors.to_rgb(self.color),0.25)
                )
            self.color  = mtpl_colors.to_hex(self.color)
        self.edgecolor  = mtpl_colors.to_hex(self.edgecolor)
        self.background = mtpl_colors.to_hex(self.background)

        self.ax.set_fc(self.background)
        
        self._patches = []
        self._lines   = []

        # Generate the face
        self.__generate_michi()

        if self.auto_adjust: self.adjust()

    # Util methods
    def _validate_features(self,features):
        """
        Validate that a `features` dictionary meets the required specifications:
            - Input is a Python dictionary
            - Feature names are in the default list
            - Feature values are numbers between 0.0 and 1.0 (except for the color feature)
            - Color feature value is a valid color
        """
        if not isinstance(features, dict):
            raise TypeError('features must be a Python dictionary')
        
        # Validate feature names
        invalid_keys = features.keys() - default_values.keys()

        if invalid_keys:
            raise KeyError(
                f'Invalid features: {list(invalid_keys)}. '
                f'Available features are: {list(default_values.keys())}.'
            )

        # Validate feature values
        for k,v in features.items():

            if k == 'color':
                if v == None: continue
                try:
                    mtpl_colors.to_rgba(v)
                except (ValueError, TypeError):
                    raise ValueError(f'Invalid color value: {v!r}.')

            else:
                if not isinstance(v, (int,float)):
                    raise TypeError(
                        f'Invalid value for feature {k!r}: expected int or float, '
                        f'got {type(v).__name__}.'
                    )

                if not 0.0 <= v <= 1.0:
                    raise ValueError(
                        f'Invalid value for feature {k!r}: {v}. '
                        'Values must be between 0.0 and 1.0.'
                    )

    def _validate_color(self,key,color):
        """
        Validate that a `colors` dictionary meets the required specifications:
            - Input is a Python dictionary
            - Color names are in the default list
            - Color values are valid
        """
        # Validate color name
        if key not in default_colors.keys():
            raise KeyError(
                f'Invalid color key: {key}. '
                f'Available color keys are: {list(default_colors.keys())}.'
            )

        # Validate color value
        try:
            mtpl_colors.to_rgba(color)
        except (ValueError, TypeError):
            raise ValueError(f'Invalid color value for {key!r}: {color!r}.')   

    def _transform_anchor_points(self,anchor):
        """Transforms normalized anchor points to the object's position and size"""
        position = np.array(self.position)
        size     = self.size
        return {k: size*v + position for k, v in anchor.items()}
    
    def _mirror(self,anchor):
        """Mirrors anchor points about the object's vertical axis"""
        new_anchor = anchor.copy()
        new_anchor[:,0] = 2*self.position[0] - new_anchor[:, 0] # Y-reflection about self.position
        return new_anchor
    
    def _perp_offset_point(self, P1, P2, offset=0.1, direction=1):
        """Returns a point offset perpendicularly from the midpoint of two points"""
        mid  = (P1 + P2) * 0.5
        v    = P2 - P1
        perp = np.array([-v[1], v[0]])
        perp /= np.linalg.norm(perp)
        return mid + direction*offset*perp
    
    def _ix(self,point):
        """Reflects a point across the x-axis"""
        return [-point[0],point[1]]
    
    def _iy(self,point):
        """Reflects a point across the y-axis"""
        return [point[0],-point[1]]
    
    def _dx(self,point,d):
        """Shifts a point horizontally by a given distance"""
        return [point[0]+d,point[1]]
    
    def _dy(self,point,d):
        """Shifts a point vertically by a given distance"""
        return [point[0],point[1]+d]
    
    def _dxy(self,point,x,y):
        """Shifts a point horizontally and vertically by given distances"""
        return [point[0]+x,point[1]+y]

    def _clear(self):
        for artist in self._patches + self._lines:
                if artist.axes is not None:
                    artist.remove()

        self._patches.clear()
        self._lines.clear()

    # Generation methods
    def __generate_michi(self):
        """Generate all the different features of the face"""
        self._clear()
            
        self.__generate_head()
        self.__generate_ears()
        self.__generate_nose()
        self.__generate_muzzle()
        self.__generate_tongue()
        self.__generate_eyes()
        self.__generate_pupils()
        self.__generate_eyebrows()
        self.__generate_whiskers()

    def __generate_head(self):
        """Generate the head patch"""
        anchor = self.__get_head(self.cheeks,self.chin,self.ears)
        points = np.vstack([
            chu.get_bezier_curve((anchor['1B'],anchor['2C'],anchor['3B']),
                                 tf=anchor['tf'],n=anchor['n']),
            chu.get_bezier_curve((anchor['4B'],anchor['5C'],anchor['6B']),
                                 ti=anchor['ti'],n=anchor['n']),
            chu.get_bezier_curve((anchor['6B'],anchor['7C'],anchor['8C'],anchor['9B']),n=40),
            chu.get_bezier_curve((anchor['9B'],anchor['10C'],anchor['11B']),
                                 tf=anchor['tf'],n=anchor['n']),
            chu.get_bezier_curve((anchor['12B'],anchor['13C'],anchor['14B']),
                                 ti=anchor['ti'],n=anchor['n']),
            chu.get_bezier_curve((anchor['14B'],anchor['15C'],anchor['1B'])),
        ])
        poly = mtpl_Polygon(
            points,closed=True,
            fc=self.colors['head'],
            ec=self.edgecolor,
            lw=self.linewidth,
            zorder=2,
            clip_on=self.clip_on,
        )
        self._patches.append(poly)
        if self._plot: self.ax.add_patch(poly)

    def __get_head(self,cheeks,chin,ears):
        """Compute head anchor points"""
        temp_anchor = self._transform_anchor_points({
            '1B'  : np.array([ 0.09887359 , 0.36170212]),
            '2C'  : np.array([ 0.18899874 , 0.49060075]),
            '3B'  : np.array([ 0.29912390 , 0.59949937]),
            '4B'  : np.array([ 0.29912390 , 0.59949937]),
            '5C'  : np.array([ 0.44677096 , 0.35415519]),
            '6B'  : np.array([ 0.53441802 , 0.04881101]),
            '7C'  : np.array([ 0.60000000+(2*cheeks-1) ,-0.46-(chin*0.35)]),
            '8C'  : np.array([-0.60000000-(2*cheeks-1) ,-0.46-(chin*0.35)]),
            '9B'  : np.array([-0.53441802 , 0.04881101]),
            '10C'  : np.array([-0.44677096 , 0.35415519]),
            '11B' : np.array([-0.29912390 , 0.59949937]),
            '12B' : np.array([-0.29912390 , 0.59949937]),
            '13C' : np.array([-0.18899874 , 0.49060075]),
            '14B' : np.array([-0.09887359 , 0.36170212]),
            '15C' : np.array([ 0.00000000 , 0.37921151]),
        })
        s = 0.65*ears
        temp_anchor['ti'] = s
        temp_anchor['tf'] = 1-s
        temp_anchor['n']  = int(20 - 8*ears)
        return temp_anchor

    def __generate_ears(self):
        """Generate the ears patchs"""
        anchor = self.__get_ear(self.ears)
        points = np.vstack([
            chu.get_bezier_curve((anchor['1B'],anchor['2C'],anchor['3B']),
                                 tf=anchor['tf'],n=anchor['n']),
            chu.get_bezier_curve((anchor['4B'],anchor['5C'],anchor['6B']),
                                 ti=anchor['ti'],n=anchor['n']),
            chu.get_bezier_curve((anchor['6B'],anchor['7C'],anchor['1B'])),
        ])
        # Left & Right
        points_all = [points, self._mirror(points)]
        for pts in points_all:
            poly = mtpl_Polygon(
                pts,closed=True,
                fc=self.colors['ear'],
                ec=self.edgecolor,
                lw=self.linewidth,
                zorder=3,
                clip_on=self.clip_on,
            )
            self._patches.append(poly)
            if self._plot: self.ax.add_patch(poly)
        # Ear fold
        if self.ears > 0.1:
            fold_points = np.vstack([
                chu.get_bezier_curve((anchor['9B'],anchor['10C'],anchor['11B'])),
                np.array([anchor['11B'],anchor['12B']]),
                np.array([anchor['12B'],anchor['9B']]),
            ])
            # Left & Right
            fold_points_all = [fold_points, self._mirror(fold_points)]
            for pts in fold_points_all:
                poly = mtpl_Polygon(
                    pts,closed=True,
                    fc=self.colors['head'],
                    ec=self.edgecolor,
                    lw=self.linewidth,
                    zorder=9,
                    clip_on=self.clip_on,
                )
                self._patches.append(poly)
                if self._plot: self.ax.add_patch(poly)

    def __get_ear(self,state):
        """Compute ear anchor points"""
        out_s = 0.65*state
        ti    = out_s
        tf    = 1-out_s
        temp_anchor = {
            '1B'  : np.array([ 0.19649561 , 0.34167709]),
            '2C'  : np.array([ 0.24397997 , 0.42932415]),
            '3B'  : np.array([ 0.29161451 , 0.47934918]),
            '4B'  : np.array([ 0.29161451 , 0.47934918]),
            '5C'  : np.array([ 0.32924906 , 0.38424280]),
            '6B'  : np.array([ 0.36670838 , 0.25657071]),
            '7C'  : np.array([ 0.28160200 , 0.32541927]),
            '9B'  : chu.quadratic_bezier(
                        tf,
                        [0.09887359,0.36170212],
                        [0.18899874,0.49060075],
                        [0.29912390,0.59949937]
                    ),
            '11B' : chu.quadratic_bezier(
                        ti,
                        [0.29912390,0.59949937],
                        [0.44677096,0.35415519],
                        [0.53441802,0.04881101]
                    ),
        }
        temp_anchor['10C'] = self._perp_offset_point(
            np.array(temp_anchor['9B']),np.array(temp_anchor['11B']),
            offset=0.05*state,direction=+1,
        )
        temp_anchor['12B'] = self._perp_offset_point(
            np.array(temp_anchor['9B']),np.array(temp_anchor['11B']),
            offset=0.15*state**0.5,direction=-1,
        )
        temp_anchor = self._transform_anchor_points(temp_anchor)
        s = 0 if state < 0.5 else 1.6*state - 0.8
        temp_anchor['ti'] = s
        temp_anchor['tf'] = 1-s
        temp_anchor['n']  = 20 if state < 0.5 else int(20 - 16*(state-0.5))
        return temp_anchor
    
    def __generate_nose(self):
        """Generate the nose patch"""
        anchor = self.__get_nose(self.nose)
        points = np.vstack([
            chu.get_bezier_curve((anchor['1B'],anchor['2C'],anchor['3B'])),
            chu.get_bezier_curve((anchor['3B'],anchor['4C'],anchor['5B'])),
            chu.get_bezier_curve((anchor['5B'],anchor['6C'],anchor['1B'])),
        ])
        poly = mtpl_Polygon(
            points,closed=True,
            fc=self.colors['nose'],ec=self.edgecolor,lw=self.linewidth,zorder=8,
            clip_on=self.clip_on,
        )
        self._patches.append(poly)
        if self._plot: self.ax.add_patch(poly)

    def __get_nose(self,size):
        """Compute nose anchor points"""
        r = 1.1*size+0.6
        return self._transform_anchor_points({
        '1B'  : r*np.array([ 0.08010012 , 0.00625782]),
        '2C'  : r*np.array([ 0.04505632 ,-0.04130162]),
        '3B'  : r*np.array([ 0.00000000 ,-0.05632040]),
        '4C'  : r*np.array([-0.04505632 ,-0.04130162]),
        '5B'  : r*np.array([-0.08010012 , 0.00625782]),
        '6C'  : r*np.array([ 0.00000000 , 0.02878598]),
    })

    def __generate_muzzle(self):
        """Generate the muzzle patch"""
        anchor = self.__get_muzzle(self.muzzle)
        points = np.vstack([
            np.array([anchor['1B'],anchor['2B']]),
            chu.get_bezier_curve((anchor['2B'],anchor['3C'],anchor['4C'],anchor['5B']),n=40),
        ])
        ghost_points = np.vstack([
            np.array([anchor['5B'],np.array([anchor['5B'][0],anchor['1B'][1]])]),
            np.array([np.array([anchor['5B'][0],anchor['1B'][1]]),anchor['1B']]),
            np.array([anchor['1B'],anchor['2B']]),
            np.array([anchor['2B'],anchor['5B']]),
        ])
        # Left & Right
        points_all = [points, self._mirror(points)]
        for pts in points_all:
            poly = mtpl_Polygon(
                pts,closed=False,
                fc=self.colors['head'],
                ec=self.colors['muzzle'],
                lw=self.linewidth,
                zorder=6,
                clip_on=self.clip_on,
            )
            self._patches.append(poly)
            if self._plot: self.ax.add_patch(poly)
        ghost_points_all = [ghost_points, self._mirror(ghost_points)]
        for pts in ghost_points_all:
            poly = mtpl_Polygon(
                pts,closed=True,
                fc=self.colors['head'],
                ec='none',
                zorder=5,
                clip_on=self.clip_on,
            )
            self._patches.append(poly)
            if self._plot: self.ax.add_patch(poly)
    
    def __get_muzzle(self,t):
        """Compute muzzle anchor points"""
        t4  = 0.26*t - 0.2
        t5x = 0.15*t - 0.15
        t5y = 0.18*t - 0.12

        return self._transform_anchor_points({
            '1B'  : np.array([ 0.00000000 ,-0.05632040]),
            '2B'  : np.array([ 0.00000000 ,-0.10000000]),
            '3C'  : np.array([ 0.00625782 ,-0.29163954+0.05]),
            '4C'  : np.array([ 0.20643304+t4 ,-0.29163954+0.05]),
            '5B'  : np.array([ 0.22403003+t5x ,-0.11389236+t5y]),
        })

    def __generate_tongue(self):
        """Generate the tongue patch"""
        anchor = self.__get_tongue(self.tongue)
        curves = [
            np.array([anchor['1B'],anchor['6B']]),
        ]
        points = np.vstack([
            np.array([anchor['1B'],anchor['2B']]),
            chu.get_bezier_curve((anchor['2B'],anchor['3C'],anchor['4C'],anchor['5B'])),
            np.array([anchor['5B'],anchor['1B']]),
        ])
        poly = mtpl_Polygon(
            points,closed=True,
            fc=self.colors['tongue'],ec=self.edgecolor,lw=self.linewidth,zorder=3,
            clip_on=self.clip_on,
        )
        for curve in curves:
            line = mtpl_Line(
                curve[:,0],
                curve[:,1],
                c=self.edgecolor,
                lw=self.linewidth,
                zorder=4,
                rasterized=self.rasterized,
                clip_on=self.clip_on
            )
            self._lines.append(line)
            if self._plot: self.ax.add_line(line)
        self._patches.append(poly)
        if self._plot: self.ax.add_patch(poly)

    def __get_tongue(self,t):
        """Compute tongue anchor points"""
        return self._transform_anchor_points({
            '1B' : np.array([ 0.0 ,-0.0563204005]),
            '2B' : np.array([ 0.05,-0.1         ]),
            '3C' : np.array([ 0.05,-(0.8*t+0.1) ]),
            '4C' : np.array([-0.05,-(0.8*t+0.1) ]),
            '5B' : np.array([-0.05,-0.1         ]),
            '6B' : np.array([ 0.0 ,-(0.28*t+0.1)]),
        })
    
    def __generate_eyes(self):
        """Generate the eyes patchs"""
        anchor = self.__get_eye(self.eye_size)
        points = np.vstack([
            chu.get_bezier_curve((anchor['1B'],anchor['2C'],anchor['3B'])),
            chu.get_bezier_curve((anchor['3B'],anchor['4C'],anchor['5B'])),
            chu.get_bezier_curve((anchor['5B'],anchor['6C'],anchor['7B'])),
            chu.get_bezier_curve((anchor['7B'],anchor['8C'],anchor['1B'])),
        ])
        # Left & Right
        points_all = [points, self._mirror(points)]
        for pts in points_all:
            poly = mtpl_Polygon(
                pts, closed=True,
                fc=self.colors['eye'],
                ec=self.edgecolor,
                lw=self.linewidth,
                zorder=6,
                clip_on=self.clip_on,
            )
            self._patches.append(poly)
            if self._plot: self.ax.add_patch(poly)

    def __get_eye(self,size):
        """Compute eye anchor points"""
        c = np.array([0.21401752,0.06382979])
        r = 4*size+1
        return self._transform_anchor_points({
            '1B'  : r*(np.array([ 0.23207131, 0.08188358])-c)+c,
            '2C'  : r*(np.array([ 0.24729668, 0.06382979])-c)+c,
            '3B'  : r*(np.array([ 0.23207131, 0.04577600])-c)+c,
            '4C'  : r*(np.array([ 0.21401752, 0.03055063])-c)+c,
            '5B'  : r*(np.array([ 0.19596373, 0.04577600])-c)+c,
            '6C'  : r*(np.array([ 0.18073837, 0.06382979])-c)+c,
            '7B'  : r*(np.array([ 0.19596373, 0.08188358])-c)+c,
            '8C'  : r*(np.array([ 0.21401752, 0.09710894])-c)+c,
        })
    
    def __generate_pupils(self):
        """Generate the pupils patchs"""
        anchor = self.__get_pupil(self.gaze)
        points = np.vstack([
            chu.get_bezier_curve((anchor['1B'],anchor['2C'],anchor['3B'])),
            chu.get_bezier_curve((anchor['3B'],anchor['4C'],anchor['1B'])),
        ])
        # Left & Right
        points_all = [points, self._mirror(points)]
        for pts in points_all:
            poly = mtpl_Polygon(
                pts,closed=True,
                fc=self.colors['pupil'],
                ec=self.edgecolor,
                lw=self.linewidth,
                zorder=7,
                clip_on=self.clip_on,
            )
            self._patches.append(poly)
            if self._plot: self.ax.add_patch(poly)

    def __get_pupil(self,pupil):
        """Compute pupil anchor points"""
        c = np.array([0.214017521902378,0.063829787234043])
        r = 0.32+(1.9-0.32)*self.eye_size
        a = 0.056*pupil - 0.028
        s = np.sign(a)
        return self._transform_anchor_points({
            '1B'  : r*(np.array([0.21401752+a , 0.12202767-s*0.15*a])-c)+c,
            '2C'  : r*(np.array([0.27221540+(1.3 if s>=0 else 3.5)*a , 0.06382979])-c)+c,
            '3B'  : r*(np.array([0.21401752+a , 0.00563190+s*0.15*a])-c)+c,
            '4C'  : r*(np.array([0.15581964+(3.5 if s>=0 else 1.3)*a , 0.06382979])-c)+c,
        })
    
    def __generate_eyebrows(self):
        """Generate the eyebrows patchs"""
        anchor = self.__get_eyebrow(self.eyebrow_h,self.eyebrow_i)
        points = np.vstack([
            chu.get_bezier_curve((anchor['1B'],anchor['2C'],anchor['3B'])),
            np.array([anchor['3B'],anchor['4B']]),
            chu.get_bezier_curve((anchor['4B'],anchor['5C'],anchor['6B'])),
            np.array([anchor['6B'],anchor['7B']]),
            chu.get_bezier_curve((anchor['7B'],anchor['8C'],anchor['9B'])),
            chu.get_bezier_curve((anchor['9B'],anchor['10C'],anchor['11B'])),
            chu.get_bezier_curve((anchor['11B'],anchor['12C'],anchor['1B'])),
        ])
        ghost_points = np.vstack([
            np.array([anchor['1B'],anchor['9B']]),
            np.array([anchor['9B'],anchor['13B']]),
            np.array([anchor['13B'],anchor['14B']]),
            np.array([anchor['14B'],anchor['1B']]),
        ])
        # Left & Right
        points_all = [points, self._mirror(points)]
        for pts in points_all:
            poly = mtpl_Polygon(
                pts,closed=True,
                fc=self.colors['eyebrow'],
                ec=self.edgecolor,
                lw=self.linewidth,
                zorder=8,
                clip_on=self.clip_on,
            )
            self._patches.append(poly)
            if self._plot: self.ax.add_patch(poly)
        ghost_points_all = [ghost_points, self._mirror(ghost_points)]
        for pts in ghost_points_all:
            poly = mtpl_Polygon(
                pts,closed=True,
                fc=self.colors['head'],
                ec='none',
                zorder=7,
                clip_on=self.clip_on,
            )
            self._patches.append(poly)
            if self._plot: self.ax.add_patch(poly)

    def __get_eyebrow(self,height,inclination):
        """Compute eyebrow anchor points"""
        c    = np.array([0.23873696,0.19605287])
        h    = 0.15*height - 0.06
        incl = 0.6*inclination - 0.3
        rmatrix = np.array([
            [np.cos(incl), -np.sin(incl)],
            [np.sin(incl),  np.cos(incl)]
        ])

        anchors = {
            '1B'  : np.array([ 0.07899669 , 0.16208659+h]),
            '2C'  : np.array([ 0.13296690 , 0.20521204+h]),
            '3B'  : np.array([ 0.17910057 , 0.21434770+h]),
            '4B'  : np.array([ 0.18335606 , 0.20037499+h]),
            '5C'  : np.array([ 0.21552567 , 0.21558494+h]),
            '6B'  : np.array([ 0.27016332 , 0.21744079+h]),
            '7B'  : np.array([ 0.25985269 , 0.19678079+h]),
            '8C'  : np.array([ 0.30598286 , 0.21624925+h]),
            '9B'  : np.array([ 0.35091847 , 0.19988603+h]),
            '10C' : np.array([ 0.33332302 , 0.18104879+h]),
            '11B' : np.array([ 0.32727498 , 0.15679140+h]),
            '12C' : np.array([ 0.22738227 , 0.18683116+h]),
        }

        # Rotation
        temp_anchor = anchors.copy()
        keys        = list(temp_anchor.keys())
        points      = np.array([temp_anchor[k] for k in keys])
        points_rot  = (rmatrix @ (points - c).T).T + c

        # Rebuild dictionary and add ghost points
        temp_anchor = {k: p for k, p in zip(keys, points_rot)}
        temp_anchor['13B'] = np.array([temp_anchor['9B'][0],
                                       np.max([0.25657071,temp_anchor['9B'][1]])])
        temp_anchor['14B'] = np.array([0,np.max([0.25657071,temp_anchor['1B'][1]])])
        return self._transform_anchor_points(temp_anchor)

    def __generate_whiskers(self):
        """Generate the whiskers patchs"""
        anchor = self.__get_whiskers(self.whiskers)
        curves = [
            chu.get_bezier_curve((anchor['1B'],anchor['2C'],anchor['3B'])),
            chu.get_bezier_curve((anchor['4B'],anchor['5C'],anchor['6B'])),
            chu.get_bezier_curve((anchor['7B'],anchor['8C'],anchor['9B'])),
        ]
        # Left & Right
        curves_all = curves + [self._mirror(c) for c in curves]
        for curve in curves_all:
            line = mtpl_Line(
                curve[:, 0],
                curve[:, 1],
                c=self.colors['whiskers'],
                lw=self.linewidth,
                zorder=3,
                rasterized=self.rasterized,
                clip_on=self.clip_on,
            )
            self._lines.append(line)
            if self._plot: self.ax.add_line(line)
            
    def __get_whiskers(self,w):
        """Compute whiskers anchor points"""
        return self._transform_anchor_points({
            '1B'  : np.array([ 0.37672090 ,-0.01627033]),
            '2C'  : chu.quadratic_bezier(w,(0.52,0.01),(0.8,0.05),(0.85,-0.05)),
            '3B'  : chu.quadratic_bezier(w,(0.625,-0.025),(0.83,-0.1),(0.9,-0.41)),
            '4B'  : np.array([ 0.36929912 ,-0.04130162]),
            '5C'  : chu.quadratic_bezier(w,(0.5,-0.03),(0.8,0.0),(0.82,-0.21)),
            '6B'  : chu.quadratic_bezier(w,(0.59,-0.07),(0.83,-0.4),(0.75,-0.58)),
            '7B'  : np.array([ 0.33172715 ,-0.06384856]),
            '8C'  : chu.quadratic_bezier(w,(0.5,-0.05),(0.8,-0.05),(0.78,-0.4)),
            '9B'  : chu.quadratic_bezier(w,(0.6,-0.155),(0.83,-0.4),(0.6,-0.625)),
        })

    # Methods
    def set_color(self,part,color):
        """:meta private:
        Sets the color of a part of the face.

        Parameters
            part : :class:`str`
                Part of the face to be colored.

            color : Any valid Matplotlib color specification
                Color applied to the selected part.
        """
        self._validate_color(part,color)   

        self.colors[part] = mtpl_colors.to_hex(color)
        if part == 'head': self.color = mtpl_colors.to_hex(color)

        self.__generate_michi()

    def adjust(self):
        """:meta private:
        Automatically adjusts the axis limits and sets the aspect ratio to :class:`"equal"` so that
        the face is displayed correctly.
        """
        p = list(self.position)
        s = self.size

        if self.ax.get_autoscalex_on(): xlim = [p[0]]*2
        else: xlim = list(self.ax.get_xlim())
        if self.ax.get_autoscaley_on(): ylim = [p[1]]*2
        else: ylim = list(self.ax.get_ylim())
        
        if xlim[0] > p[0]-s*0.7: xlim[0] = p[0]-s*0.7
        if xlim[1] < p[0]+s*0.7: xlim[1] = p[0]+s*0.7
        if ylim[0] > p[1]-s*0.7: ylim[0] = p[1]-s*0.7
        if ylim[1] < p[1]+s*0.7: ylim[1] = p[1]+s*0.7

        self.ax.set_xlim(xlim)
        self.ax.set_ylim(ylim)
        self.ax.set_aspect('equal')
    
class MichinoffGrid():
    def __init__(self,features,data,**kwargs):
        if data is None:
            raise ValueError(
                "You passed a string as the value of a feature, Michinoff assumes you're working in"
                ' dataset-based mode.\n'
                'In dataset-based mode, you must provide `data` as a tabular data structure (2D '
                'numpy.ndarray, pandas.DataFrame or astropy.table.Table).'
            ) 
        if len(data) <= 1:
            raise ValueError(f'The size of your data must be at least 2 (yours is {len(data)})') 

        # Initialize parameters
        self.__dict__.update(kwargs)

        self.features = features
        self.data     = chu.minmax(data,exclude=self.exclude,ranges=self.ranges)

        if self.cmap is None:
            self.cmap = sns.blend_palette(
                ['#473e32','#916c38','#fff5da','#f6cda1','#ffc022'],
                as_cmap=True
            )
        elif isinstance(self.cmap, str):
            self.cmap = sns.color_palette(self.cmap,as_cmap=True)
        else:
            self.cmap = self.cmap

        self.faces = []

        grid_keys   = ['figure','tags','ranges','exclude','cmap']
        self.kwargs = {k:v for k,v in kwargs.items() if k not in grid_keys}

        self.kwargs['position'] = (0,0)
        self.kwargs['clip_on']  = False

        plt.close()
        self.__create_grid()
        self.__plot_faces()
        
    def __update_fig(self):
        for axi in np.hstack(self.ax):
            axi.set_xlim(-0.9,0.9)
            axi.set_ylim(-0.9,0.9)
            axi.set_aspect('equal')
            axi.set_xticks([])
            axi.set_yticks([])
            for s in axi.spines: axi.spines[s].set_visible(False)

    def __create_grid(self):
        best_grid = chu._optimal_grid(len(self.data),*self.figure.get_size_inches())

        self.figure,self.ax = plt.subplots(
            best_grid['nrows'],
            best_grid['ncols'],
            figsize=(best_grid['w'],best_grid['h'])
        )

        self.figure.subplots_adjust(wspace=0.05,hspace=0.05)
        self.__update_fig()

    def __plot_faces(self):
        axes = np.hstack(self.ax)
        for i,values in self.data.iterrows():
            face_features = {}
            if len(self.features) > 0:
                for f,v in self.features.items():

                    if f == 'color':
                        if self.features[f].startswith('#'):
                            face_features[f] = mtpl_colors.to_rgba(v)
                        else:
                            face_features[f] = self.cmap(values[v])
                        continue

                    if not isinstance(self.features[f], str): face_features[f] = v
                    else: face_features[f] = values[v]

            self.kwargs['ax'] = axes[i]
            
            self.faces.append(MichinoffFace(
                face_features,
                auto_adjust = False,
                **self.kwargs,
            ))

        if self.tags is not None:
            for i,t in enumerate(self.tags):
                axes[i].text(0,-0.72,t,va='center',ha='center')

        self.__update_fig()


# class MichinoffLegend() coming soon!