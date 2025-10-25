from helper_classes import *
import matplotlib.pyplot as plt

# helper: return a unit surface-normal for any primitive
def get_obj_normal(obj, point):
    if isinstance(obj, (Plane, Triangle)):
        return obj.normal
    if isinstance(obj, Sphere):
        return normalize(point - obj.center)
    raise TypeError("unknown primitive type")


def render_scene(camera, ambient, lights, objects, screen_size, max_depth):
    width, height = screen_size
    ratio = float(width) / height
    screen = (-1, 1 / ratio, 1, -1 / ratio)  # left, top, right, bottom

    image = np.zeros((height, width, 3))

    for i, y in enumerate(np.linspace(screen[1], screen[3], height)):
        for j, x in enumerate(np.linspace(screen[0], screen[2], width)):
            # screen is on origin
            pixel = np.array([x, y, 0])
            origin = camera
            direction = normalize(pixel - origin)
            ray = Ray(origin, direction)

            color = np.zeros(3)

            # This is the main loop where each pixel color is computed.
            # TODO
            nearest_obj, t_hit = ray.nearest_intersected_object(objects)

            if nearest_obj is None:                 
                color = ambient.copy()
            else:
                hit_point = origin + direction * t_hit
                color = get_color(ray,                  
                                  nearest_obj,         
                                  ambient, lights,     
                                  hit_point, objects,   
                                  1, max_depth)        
            
            # We clip the values between 0 and 1 so all pixel values will make sense.
            image[i, j] = np.clip(color,0,1)

    return image


def get_color(ray, obj, ambient, lights, hit, objects,
              depth, max_depth):
    N = get_obj_normal(obj, hit)
    V = -ray.direction
    color = ambient * obj.ambient

    # ---------- direct lighting ----------
    for light in lights:
        shadow_orig = hit + N*1e-4
        L_ray       = light.get_light_ray(shadow_orig)
        L           = L_ray.direction
        I_light     = light.get_intensity(hit)

        blocker, t_blk = L_ray.nearest_intersected_object(objects)
        # hard‐shadow
        if isinstance(light, DirectionalLight):
            if blocker: continue
        else:
            if blocker and t_blk < light.get_distance_from_light(hit):
                continue

        # diffuse
        diff = max(np.dot(N, L), 0.0)
        color += diff * I_light * obj.diffuse

        # specular
        R = reflected(-L, N)
        spec = max(np.dot(R, V), 0.0) ** obj.shininess
        color += spec * I_light * obj.specular

    # ---------- recursive reflection ----------
    if depth < max_depth and obj.reflection > 0:
        refl_orig = hit + N*1e-4
        refl_dir  = reflected(ray.direction, N)
        refl_ray  = Ray(refl_orig, refl_dir)
        hit_obj, t_refl = refl_ray.nearest_intersected_object(objects)
        if hit_obj:
            refl_hit = refl_orig + refl_dir * t_refl
            color += obj.reflection * get_color(
                refl_ray, hit_obj,
                ambient, lights,
                refl_hit, objects,
                depth+1, max_depth
            )

    # ---------- relaxed refraction (“glass”) ----------
    if depth < max_depth and obj.refraction > 0.0:
        refr_orig = hit - N * 1e-4
        refr_dir  = ray.direction
        refr_ray  = Ray(refr_orig, refr_dir)

        hit_obj2, t2 = refr_ray.nearest_intersected_object(objects)
        if hit_obj2:
            refr_hit = refr_orig + refr_dir * t2
            color += obj.refraction * get_color(
                refr_ray, hit_obj2,
                ambient, lights,
                refr_hit, objects,
                depth+1, max_depth
            )

    return np.clip(color, 0.0, 1.0)


def make_cube(center, size, material):
    s = size / 2
    cx, cy, cz = center
    vertices = [
        np.array([cx - s, cy - s, cz - s]),
        np.array([cx + s, cy - s, cz - s]),
        np.array([cx + s, cy + s, cz - s]),
        np.array([cx - s, cy + s, cz - s]),
        np.array([cx - s, cy - s, cz + s]),
        np.array([cx + s, cy - s, cz + s]),
        np.array([cx + s, cy + s, cz + s]),
        np.array([cx - s, cy + s, cz + s]),
    ]
    faces = [
        (0,1,2), (0,2,3),  # back
        (4,5,6), (4,6,7),  # front
        (0,1,5), (0,5,4),  # bottom
        (2,3,7), (2,7,6),  # top
        (1,2,6), (1,6,5),  # right
        (0,3,7), (0,7,4),  # left
    ]
    tris = []
    for i0,i1,i2 in faces:
        tri = Triangle(vertices[i0], vertices[i1], vertices[i2])
        tri.set_material(**material)
        tris.append(tri)
    return tris

def your_own_scene():
  
    glass = dict(ambient=[0.1,0.1,0.2], diffuse=[0.2,0.2,0.3], specular=[1,1,1], shininess=150, reflection=0.1, refraction=0.9)
    glowing_red = dict(ambient=[1.0,0.0,0.0], diffuse=[1.0,0.0,0.0], specular=[0.7,0.3,0.3], shininess=1, reflection=0.0, refraction=0.0)
    dark_ground = dict(ambient=[0.05,0.05,0.05], diffuse=[0.1,0.1,0.1], specular=[0.1,0.1,0.1], shininess=5, reflection=0.3, refraction=0)
    ground = Plane([0,1,0], [0,-0.5,0])
    ground.set_material(**dark_ground)
    cube_center = np.array([0,0,0])
    cube_size = 0.8
    transparent_cube = make_cube(cube_center, cube_size, glass)
    sphere_inside_cube = Sphere(cube_center, 0.2)
    sphere_inside_cube.set_material(**glowing_red )

    objects = transparent_cube + [sphere_inside_cube, ground]

    lights = [
        PointLight(intensity=np.array([1.0, 1.0, 0.8]), position=np.array([2, 3, 1]), kc=0.1, kl=0.05, kq=0.02),      
        DirectionalLight(intensity=np.array([0.5, 0.6, 0.8]), direction=np.array([-1, -0.5, -1]))
    ]

    camera = np.array([1,0.5,3])
    return camera, lights, objects



def make_heart_mesh(center, scale=0.3):

    cx, cy, cz = center

    A = np.array([cx - scale,     cy + scale*0.5, cz])
    B = np.array([cx,             cy + scale*1.1, cz])
    C = np.array([cx + scale,     cy + scale*0.5, cz])
    D = np.array([cx - scale*1.15, cy - scale*0.1, cz])
    E = np.array([cx + scale*1.15, cy - scale*0.1, cz])
    F = np.array([cx,             cy - scale*1.2, cz])

    reds = [
        [1.0, 0.35, 0.35],
        [1.0, 0.15, 0.35],
        [0.9, 0.08, 0.18],
        [1.0, 0.22, 0.45],
        [0.8, 0.12, 0.30],
        [1.0, 0.10, 0.24],
    ]

    tris = []
  
    tri1 = Triangle(A, B, D)
    tri1.set_material(ambient=reds[0], diffuse=reds[0], specular=[0.3,0.1,0.1], shininess=20, reflection=0.02)
    tris.append(tri1)
   
    tri2 = Triangle(B, C, E)
    tri2.set_material(ambient=reds[1], diffuse=reds[1], specular=[0.3,0.1,0.1], shininess=20, reflection=0.02)
    tris.append(tri2)
    
    tri3 = Triangle(B, D, E)
    tri3.set_material(ambient=reds[2], diffuse=reds[2], specular=[0.3,0.1,0.1], shininess=20, reflection=0.02)
    tris.append(tri3)
   
    tri4 = Triangle(D, F, B)
    tri4.set_material(ambient=reds[3], diffuse=reds[3], specular=[0.3,0.1,0.1], shininess=20, reflection=0.01)
    tris.append(tri4)
  
    tri5 = Triangle(B, F, E)
    tri5.set_material(ambient=reds[4], diffuse=reds[4], specular=[0.3,0.1,0.1], shininess=20, reflection=0.01)
    tris.append(tri5)
    
    tri6 = Triangle(D, E, F)
    tri6.set_material(ambient=reds[5], diffuse=reds[5], specular=[0.3,0.1,0.1], shininess=20, reflection=0.01)
    tris.append(tri6)

    return tris


def your_own_scene2():
  
    green = dict(ambient=[0.13,0.6,0.19], diffuse=[0.18,0.82,0.18], specular=[0.05,0.17,0.05], shininess=10, reflection=0.09)
    blue = dict(ambient=[0.19,0.25,0.8], diffuse=[0.2,0.35,0.9], specular=[0.1,0.12,0.16], shininess=10, reflection=0)
    ground_y = -0.5
    ground = Plane([0,1,0], [0,ground_y,0])
    ground.set_material(**green)
    background = Plane([0,0,1], [0,0,-1.2])
    background.set_material(**blue)
  
    heart_center = np.array([0, 0, 0])
    heart = make_heart_mesh(heart_center, scale=0.30)
 
    lights = [
        PointLight(intensity=np.array([1.1, 0.6, 0.7]), position=np.array([0.7, 0.9, 1.0]), kc=0.1, kl=0.1, kq=0.14),
        PointLight(intensity=np.array([0.7, 0.6, 1.1]), position=np.array([-0.7, 0.9, 1.0]), kc=0.1, kl=0.1, kq=0.14)
    ]
    camera = np.array([0.0, 1.3, 1.10])

    objects = heart + [ground, background]

    return camera, lights, objects
