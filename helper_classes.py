import numpy as np


# This function gets a vector and returns its normalized form.
def normalize(vector):
    return vector / np.linalg.norm(vector)


# This function gets a vector and the normal of the surface it hit
# This function returns the vector that reflects from the surface
def reflected(vector, axis):
    # TODO:
    v = np.array([0,0,0])
    proj = (np.dot(vector, axis) / np.dot(axis, axis)) * axis
    v = vector - 2 * proj
    return v

## Lights


class LightSource:
    def __init__(self, intensity):
        self.intensity = intensity


class DirectionalLight(LightSource):

    def __init__(self, intensity, direction):
        super().__init__(intensity)
        # TODO
        self.direction = normalize(direction) 

    # This function returns the ray that goes from the light source to a point
    def get_light_ray(self,intersection_point):
        # TODO
        return Ray(intersection_point, - self.direction) 

    # This function returns the distance from a point to the light source
    def get_distance_from_light(self, intersection):
        #TODO
        return np.inf

    # This function returns the light intensity at a point
    def get_intensity(self, intersection):
        #TODO
        return self.intensity


class PointLight(LightSource):
    def __init__(self, intensity, position, kc, kl, kq):
        super().__init__(intensity)
        self.position = np.array(position)
        self.kc = kc
        self.kl = kl
        self.kq = kq

    # This function returns the ray that goes from a point to the light source
    def get_light_ray(self,intersection):
        return Ray(intersection, normalize(self.position - intersection))

    # This function returns the distance from a point to the light source
    def get_distance_from_light(self,intersection):
        #TODO
        return np.linalg.norm(intersection - self.position)

    # This function returns the light intensity at a point
    def get_intensity(self, intersection):
        # calculate distance between light source and intersection 
        # calculate and return the light intensity based on kc, kl, kq
        #TODO
        d  = self.get_distance_from_light(intersection)
        factor = self.kc + self.kl * d + self.kq * d ** 2
        return self.intensity / factor



class SpotLight(LightSource):
    def __init__(self, intensity, position, direction, kc, kl, kq):
        super().__init__(intensity)
        self.position = np.array(position)
        self.direction = normalize(np.array(direction))
        self.kc = kc
        self.kl = kl
        self.kq = kq


    # This function returns the ray that goes from the light source to a point
    def get_light_ray(self, intersection):
        #TODO
        return Ray(intersection, normalize(self.position - intersection))

    def get_distance_from_light(self, intersection):
        #TODO
        return np.linalg.norm(intersection - self.position)


    def get_intensity(self, intersection):
        #TODO
        v = normalize(intersection - self.position)
        d = self.get_distance_from_light(intersection)
        return self.intensity * (np.dot(v, self.direction) / (self.kc + self.kl * d + self.kq * (d ** 2)))



class Ray:
    def __init__(self, origin, direction):
        self.origin = origin
        self.direction = normalize(direction) 

    # The function is getting the collection of objects in the scene and looks for the one with minimum distance.
    # The function should return the nearest object and its distance (in two different arguments)
    def nearest_intersected_object(self, objects, t_min=1e-4, t_max=np.inf):
            """
            Returns (nearest_object, t_hit).  If nothing is hit → (None, np.inf).
            """
            nearest_obj = None
            min_t       = t_max

            for obj in objects:
                hit = obj.intersect(self)          # (t , inner_primitive)  or None
                if hit is None:
                    continue
                t_hit, inner_obj = hit          

                if t_min < t_hit < min_t:
                    min_t       = t_hit
                    nearest_obj = inner_obj        

            return nearest_obj, min_t 


class Object3D:
    def set_material(self, ambient, diffuse, specular, shininess, reflection, refraction=0.0):
        self.ambient = np.asarray(ambient, dtype=float)
        self.diffuse = np.asarray(diffuse, dtype=float)
        self.specular = np.asarray(specular, dtype=float)
        self.shininess = float(shininess)
        self.reflection = float(reflection)
        self.refraction = float(refraction)

        

class Plane(Object3D):
    def __init__(self, normal, point):
        self.normal = np.array(normal)
        self.point = np.array(point)

    def intersect(self, ray: Ray):
        v = self.point - ray.origin
        t = np.dot(v, self.normal) / (np.dot(self.normal, ray.direction) + 1e-6)
        if t > 0:
            return t, self
        else:
            return None


class Triangle(Object3D):
    """
        C
        /\
       /  \
    A /____\ B

    The fornt face of the triangle is A -> B -> C.
    
    """
    def __init__(self, a, b, c):
        self.a = np.array(a)
        self.b = np.array(b)
        self.c = np.array(c)
        self.normal = self.compute_normal()

    # computes normal to the trainagle surface. Pay attention to its direction!
    def compute_normal(self):
        # TODO
        e1 = self.b - self.a
        e2 = self.c - self.a
        return normalize(np.cross(e1, e2))

    def intersect(self, ray: Ray):
        # Cross product method
        # TODO
        # ---------- ray–plane hit ----------
        # plane equation: n·X + d = 0  ,  d = –n·A
        d  = -np.dot(self.normal, self.a)
        denom  = np.dot(self.normal, ray.direction)
        if denom == 0:                      # ray exactly parallel to plane
            return None

        t = -(np.dot(self.normal, ray.origin) + d) / denom
        if t < 0:                           # hit is behind the camera
            return None

        # ---------- candidate point ----------
        P = ray.origin + t * ray.direction

        # ---------- cross‑product edge test ----------
        flag1 = np.dot(np.cross(self.c - self.b, P - self.b), self.normal) >= 0
        flag2 = np.dot(np.cross(self.b - self.a, P - self.a), self.normal) >= 0
        flag3 = np.dot(np.cross(self.a - self.c, P - self.c), self.normal) >= 0

        if flag1 and flag2 and flag3:       # P is inside ABC
            return t, self
        return None

class Diamond(Object3D):
    """     
            D
            /\*\
           /==\**\
         /======\***\
       /==========\***\
     /==============\****\
   /==================\*****\
A /&&&&&&&&&&&&&&&&&&&&\ B &&&/ C
   \==================/****/
     \==============/****/
       \==========/****/
         \======/***/
           \==/**/
            \/*/
             E 
    
    Similar to Traingle, every from face of the diamond's faces are:
        A -> B -> D
        B -> C -> D
        A -> C -> B
        E -> B -> A
        E -> C -> B
        C -> E -> A
    """
    def __init__(self, v_list):
        self.v_list = v_list
        self.triangle_list = self.create_triangle_list()

    def create_triangle_list(self):
        l = []
        t_idx = [
                [0,1,3],
                [1,2,3],
                [0,3,2],
                 [4,1,0],
                 [4,2,1],
                 [2,4,0]]
        # TODO
        for i0, i1, i2 in t_idx:
            l.append(Triangle(self.v_list[i0],
                              self.v_list[i1],
                              self.v_list[i2]))
        return l

    def apply_materials_to_triangles(self):
        # TODO
        for tri in self.triangle_list:
            tri.set_material(self.ambient,  # Ka
                             self.diffuse,  # Kd
                             self.specular, # Ks
                             self.shininess,
                             self.reflection)

    def intersect(self, ray: Ray):
        # TODO
        min_t   = np.inf     # closest hit‑distance so far
        min_obj = None       # the specific Triangle that was hit

        for triangle in self.triangle_list:
            hit = triangle.intersect(ray)      # (t, triangle) or None
            if hit is not None:
                t, _ = hit                     # _ is the same triangle
                if t < min_t:
                    min_t, min_obj = t, triangle

        if min_obj is not None:
            return min_t, min_obj              # hit → return inner triangle
        return None             

class Sphere(Object3D):
    def __init__(self, center, radius: float):
        self.center = center
        self.radius = radius

    def intersect(self, ray: Ray):
        #TODO
       # (O + tD − C)·(O + tD − C) = r²
        oc = ray.origin - self.center

        a = np.dot(ray.direction, ray.direction)         
        b = 2.0 * np.dot(oc, ray.direction)
        c = np.dot(oc, oc) - self.radius ** 2

        discriminant = b * b - 4 * a * c
        if discriminant < 0:
            return None                                   
        sqrt_disc = np.sqrt(discriminant)
        t1 = (-b - sqrt_disc) / (2 * a)
        t2 = (-b + sqrt_disc) / (2 * a)

        if t1 > 0 and t2 > 0:
            t_hit = min(t1, t2)
        elif t1 > 0:
            t_hit = t1
        elif t2 > 0:
            t_hit = t2
        else:
            return None                                 

        return t_hit, self