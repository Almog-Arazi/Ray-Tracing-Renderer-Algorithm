# Ray Tracing Renderer - Photorealistic 3D Graphics

A Python implementation of a ray tracing renderer that simulates light behavior to create photorealistic 3D images. This project demonstrates the fundamental techniques used in modern rendering engines and CGI applications, capable of producing high-quality images with realistic lighting, shadows, reflections, and refractions.

## Table of Contents
- [Overview](#overview)
- [Ray Tracing Algorithm](#ray-tracing-algorithm)
- [Implementation Details](#implementation-details)
- [Rendering Scenes](#rendering-scenes)
- [Technical Features](#technical-features)
- [Usage](#usage)
- [Requirements](#requirements)
- [Authors](#authors)

## Overview

Ray tracing is a rendering technique that generates images by tracing the path of light rays through pixels in an image plane, simulating the physical behavior of light as it interacts with virtual objects. Unlike traditional rasterization methods, ray tracing can naturally produce:

- Accurate reflections and refractions
- Realistic shadows (hard and soft)
- Global illumination effects
- Physically-based lighting

While computationally expensive, ray tracing produces highly realistic images and is the foundation of modern film production, architectural visualization, and high-end video game graphics.

## Ray Tracing Algorithm

### Core Pipeline

The ray tracing algorithm follows these fundamental steps for each pixel:

1. **Ray Generation**: Cast a ray from the camera through each pixel
2. **Intersection Testing**: Find which objects the ray intersects
3. **Shading**: Calculate color based on lighting and material properties
4. **Recursive Tracing**: Handle reflections and refractions
5. **Color Accumulation**: Combine all contributions to final pixel color

### Detailed Algorithm Steps

#### 1. Camera and Ray Generation

The renderer uses a **pinhole camera model**:

```
For each pixel (x, y) in the image:
    1. Map pixel coordinates to screen space [-1, 1]
    2. Create ray origin at camera position
    3. Create ray direction from camera through pixel
    4. Trace ray into scene
```

The screen is positioned at the origin, and rays are cast from the camera position through each screen pixel.

#### 2. Ray-Object Intersection

The engine supports multiple geometric primitives, each with specialized intersection algorithms:

**Plane Intersection:**
- Uses the plane equation: **n · X + d = 0**
- Compute t where ray intersects plane
- Time Complexity: O(1)

**Triangle Intersection:**
- Ray-plane intersection first
- Cross-product edge test to verify point is inside triangle
- Uses barycentric coordinates with epsilon tolerance
- Time Complexity: O(1)

**Sphere Intersection:**
- Solve quadratic equation: **(O + tD - C) · (O + tD - C) = r²**
- Discriminant determines if ray hits sphere
- Returns closest positive intersection
- Time Complexity: O(1)

**Diamond (Composite Object):**
- Composed of 6 triangles forming a diamond shape
- Tests intersection with all triangles
- Returns closest intersection
- Time Complexity: O(number of triangles)

**Finding Nearest Object:**
```python
def nearest_intersected_object(ray, objects):
    nearest_obj = None
    min_t = infinity
    
    for obj in objects:
        t = obj.intersect(ray)
        if t is not None and t < min_t:
            min_t = t
            nearest_obj = obj
    
    return nearest_obj, min_t
```

#### 3. Lighting and Shading

The renderer implements the **Phong reflection model** with three components:

**Ambient Lighting:**
```
I_ambient = k_a * I_a
```
- Provides base illumination
- Simulates indirect light bouncing in environment
- Prevents completely black shadows

**Diffuse Reflection (Lambertian):**
```
I_diffuse = k_d * I_light * max(N · L, 0)
```
- Simulates matte surfaces
- Light scatters equally in all directions
- Intensity depends on angle between surface normal (N) and light direction (L)

**Specular Reflection (Phong):**
```
I_specular = k_s * I_light * max(R · V, 0)^shininess
```
- Simulates shiny surfaces
- Creates highlights
- R is reflection direction, V is view direction
- Shininess controls highlight size

**Total Color Calculation:**
```
Color = Ambient + Σ(Diffuse + Specular) for each light
```

#### 4. Light Sources

The renderer supports three types of light sources:

**Directional Light:**
- Simulates distant light source (like the sun)
- All rays parallel
- No attenuation with distance
- Distance from light = infinity

**Point Light:**
- Emits light equally in all directions
- Intensity decreases with distance
- Attenuation formula: `I / (k_c + k_l*d + k_q*d²)`
- Simulates light bulbs, torches

**Spot Light:**
- Point light with directional constraint
- Creates cone of light
- Intensity depends on angle to light direction
- Attenuation: `I * (V·D) / (k_c + k_l*d + k_q*d²)`

#### 5. Shadow Calculation

**Hard Shadows Algorithm:**
```
For each light source:
    1. Create shadow ray from hit point toward light
    2. Offset ray origin slightly to avoid self-intersection (epsilon = 1e-4)
    3. Test if any object blocks the path to light
    4. If blocked:
        - Skip light contribution
    5. If not blocked:
        - Add diffuse and specular components
```

Implementation detail: Shadow rays are offset by `N * 1e-4` to prevent numerical precision issues.

#### 6. Recursive Reflections

For reflective surfaces (reflection coefficient > 0):

```
Algorithm Reflection(ray, obj, hit_point, depth):
    if depth >= max_depth:
        return black
    
    if obj.reflection > 0:
        1. Calculate reflection direction: R = V - 2(V·N)N
        2. Create reflection ray from hit point
        3. Offset origin by N * epsilon
        4. Find nearest object hit by reflection ray
        5. Recursively calculate color at reflection hit
        6. Add: obj.reflection * reflected_color
```

Reflection depth is limited to prevent infinite recursion (typically max_depth = 3).

#### 7. Refraction (Relaxed Model)

For transparent/glass-like objects (refraction coefficient > 0):

```
Algorithm Refraction(ray, obj, hit_point, depth):
    if depth >= max_depth:
        return black
    
    if obj.refraction > 0:
        1. Create refraction ray in same direction as incident ray
        2. Offset origin by -N * epsilon (into the surface)
        3. Find object hit by refraction ray
        4. Recursively calculate color
        5. Add: obj.refraction * refracted_color
```

Note: This implements a simplified refraction model that continues in the same direction, suitable for viewing objects through transparent containers.

### Algorithm Pseudocode

```
function RayTrace(camera, scene, width, height):
    image = new Image(width, height)
    
    for y = 0 to height:
        for x = 0 to width:
            // Generate primary ray
            ray = generate_ray(camera, x, y)
            
            // Trace ray
            color = trace_ray(ray, scene, depth=0, max_depth=3)
            
            // Store pixel color
            image[y][x] = clip(color, 0, 1)
    
    return image


function trace_ray(ray, scene, depth, max_depth):
    // Find nearest intersection
    obj, t = ray.nearest_intersected_object(scene.objects)
    
    if obj is None:
        return ambient_color
    
    hit_point = ray.origin + ray.direction * t
    normal = get_normal(obj, hit_point)
    view_dir = -ray.direction
    
    // Start with ambient lighting
    color = scene.ambient * obj.ambient
    
    // Add contribution from each light source
    for light in scene.lights:
        // Shadow test
        if not in_shadow(hit_point, light, scene.objects):
            light_dir = get_light_direction(light, hit_point)
            intensity = light.get_intensity(hit_point)
            
            // Diffuse
            diffuse = max(dot(normal, light_dir), 0)
            color += diffuse * intensity * obj.diffuse
            
            // Specular
            reflect_dir = reflect(-light_dir, normal)
            specular = max(dot(reflect_dir, view_dir), 0) ^ obj.shininess
            color += specular * intensity * obj.specular
    
    // Recursive reflection
    if depth < max_depth and obj.reflection > 0:
        reflect_ray = create_reflection_ray(hit_point, ray.direction, normal)
        reflected_color = trace_ray(reflect_ray, scene, depth+1, max_depth)
        color += obj.reflection * reflected_color
    
    // Recursive refraction
    if depth < max_depth and obj.refraction > 0:
        refract_ray = create_refraction_ray(hit_point, ray.direction, normal)
        refracted_color = trace_ray(refract_ray, scene, depth+1, max_depth)
        color += obj.refraction * refracted_color
    
    return clip(color, 0, 1)
```

## Implementation Details

### Class Architecture

```
Object3D (Base Class)
├── Material Properties: ambient, diffuse, specular, shininess, reflection, refraction
│
├── Plane
│   └── intersect(ray) → (t, self) or None
│
├── Triangle
│   ├── compute_normal() → normalized cross product
│   └── intersect(ray) → cross-product edge test
│
├── Sphere
│   ├── center, radius
│   └── intersect(ray) → solve quadratic equation
│
└── Diamond
    ├── Composed of 6 triangles
    ├── create_triangle_list()
    └── intersect(ray) → test all triangles

LightSource (Base Class)
├── intensity
│
├── DirectionalLight
│   ├── direction
│   └── get_intensity() → constant
│
├── PointLight
│   ├── position, kc, kl, kq
│   └── get_intensity() → attenuated by distance
│
└── SpotLight
    ├── position, direction, kc, kl, kq
    └── get_intensity() → attenuated by distance and angle

Ray
├── origin, direction
└── nearest_intersected_object(objects) → (obj, t)
```

### Key Implementation Methods

**Surface Normal Calculation:**
```python
def get_obj_normal(obj, point):
    if isinstance(obj, (Plane, Triangle)):
        return obj.normal
    if isinstance(obj, Sphere):
        return normalize(point - obj.center)
```

**Reflection Vector:**
```python
def reflected(vector, axis):
    # R = V - 2(V·N)N
    proj = (dot(vector, axis) / dot(axis, axis)) * axis
    return vector - 2 * proj
```

**Material Properties:**
- `ambient`: Base color in shadow (K_a)
- `diffuse`: Matte surface color (K_d)
- `specular`: Highlight color (K_s)
- `shininess`: Highlight size (α)
- `reflection`: Mirror-like reflection amount [0-1]
- `refraction`: Transparency amount [0-1]

## Rendering Scenes

### Scene 1: Hello Ray Tracing

**Description:** Two intersecting planes with different colors demonstrating basic ray tracing and camera functionality.

**Features:**
- Plane intersection
- Basic materials and colors
- Ambient lighting
- Point light source

**Configuration:**
- Camera: [0.5, 0.5, 1]
- Resolution: 256×256
- Max recursion depth: 1

![Scene 1](scene1.png)

**Technical Notes:**
- Purple plane (normal: [0,1,0]) acts as floor
- Blue plane (normal: [0,0,1]) acts as background
- Demonstrates basic Phong shading model

---

### Scene 2: Triangles and Shadows

**Description:** Single triangle casting shadow on a plane, demonstrating geometric primitive rendering and hard shadows.

**Features:**
- Triangle intersection using cross-product test
- Directional light source
- Hard shadow implementation
- Green plane, yellow triangle

**Configuration:**
- Camera: [0, 0, 1]
- Light: Directional [-1, -1, -1]
- Resolution: 256×256

![Scene 2](scene2.png)

**Technical Notes:**
- Triangle vertices form a 3D shape in space
- Shadow ray testing implemented
- Directional light has infinite distance
- Shadow appears on the background plane

---

### Scene 3: Diamond with Reflections

**Description:** Diamond mesh (6 triangles) demonstrating composite objects and recursive reflections.

**Features:**
- Diamond composite object (6-triangle mesh)
- Recursive reflections (depth = 3)
- Multiple reflective surfaces
- Floor and background planes

**Configuration:**
- Camera: [0, 0.5, 0.5]
- Point light at origin
- Max depth: 3 (recursive reflections)

![Scene 3](scene3.png)

**Technical Notes:**
- Diamond composed of 6 triangular faces
- Red highlights from specular reflection
- Floor reflects the diamond
- Multiple bounces of light calculated recursively

---

### Scene 4: Spheres with Reflections

**Description:** Two spheres with different materials demonstrating sphere intersection and inter-object reflections.

**Features:**
- Sphere-ray intersection (quadratic equation)
- Inter-object reflections
- Different reflection coefficients
- Multiple materials

**Spheres:**
- Red sphere: high reflectivity (r=1.0)
- Green sphere: lower reflectivity (r=0.2)

**Configuration:**
- Camera: [0, 0, 1]
- Point light: [1, 1.5, 1]
- Resolution: 256×256
- Max depth: 3

![Scene 4](scene4.png)

**Technical Notes:**
- Red sphere reflects green sphere
- Green sphere reflects environment
- Floor shows reflections of both spheres
- Demonstrates multiple recursive reflection levels

---

### Scene 5: Multiple Light Sources

**Description:** Three colored spotlights illuminating a white plane, demonstrating light mixing and spotlight implementation.

**Features:**
- Three spotlight sources (RGB)
- Additive color mixing
- Directional spotlight cones
- Light intensity attenuation

**Lights:**
- Blue spotlight: [0.5, 0.5, 0]
- Green spotlight: [-0.5, 0.5, 0]
- Red spotlight: [0, -0.5, 0]

**Configuration:**
- Camera: [0, 0, 1]
- White background plane
- No ambient light

![Scene 5](scene5.png)

**Technical Notes:**
- Demonstrates spotlight angle-based intensity
- Color mixing: R+G+B creates white in center
- Each light attenuates with distance
- Shows additive color model in practice

---

### Scene 6: Refraction - Object Inside Object

**Description:** Custom creative scene with transparent cube containing a glowing sphere, demonstrating refraction through transparent objects.

**Features:**
- Refraction implementation (simplified model)
- Transparent cube (12 triangles)
- Object visibility through transparent container
- Multiple light sources
- Ground plane with reflections

**Objects:**
- Glass cube (refraction = 0.9, reflection = 0.1)
- Red glowing sphere inside
- Reflective ground plane

**Lights:**
- Point light: warm white
- Directional light: cool blue

**Configuration:**
- Camera: [1, 0.5, 3]
- Max depth: 3

![Scene 6](scene6.png)

**Technical Notes:**
- Cube constructed from 12 triangles (6 faces)
- Relaxed refraction: continues in same direction
- Inner sphere visible through multiple transparent faces
- Ground reflects the entire composition
- Demonstrates layered transparency

---

### Bonus: Triangle Mesh - Heart Shape

**Description:** Custom triangle mesh forming a 3D heart shape, demonstrating artistic mesh creation with minimal triangles.

**Features:**
- 6-triangle mesh forming heart shape
- Different shades of red per triangle
- Creative geometry with minimal primitives
- Two-light setup for depth

**Configuration:**
- 6 triangles with varying red colors
- Point lights: pink-tinted and blue-tinted
- Green ground, blue background
- Camera: [0, 1.3, 1.1]

![Bonus Heart](bonus_special_heart.png)

**Technical Notes:**
- Heart mesh created procedurally from 6 vertices
- Each triangle has unique material for color variation
- Low-poly aesthetic with strategic coloring
- Demonstrates creative use of minimal geometry
- Two lights create depth and dimension

**Mesh Construction:**
- Vertices positioned to create heart silhouette
- Triangles share edges for continuous surface
- Front-facing triangles for proper rendering
- Strategic vertex placement creates recognizable shape

---

## Technical Features

### Supported Primitives
- **Planes**: Infinite flat surfaces
- **Triangles**: Basic polygon with barycentric coordinate testing
- **Spheres**: Quadratic intersection testing
- **Diamonds**: 6-triangle composite mesh
- **Custom Meshes**: Arbitrary triangle meshes (demonstrated with heart)

### Lighting Models
- **Ambient**: Base illumination level
- **Diffuse**: Lambertian reflection (matte surfaces)
- **Specular**: Phong highlights (shiny surfaces)
- **Three Light Types**: Directional, Point, Spotlight

### Advanced Effects
- **Hard Shadows**: Binary visibility testing with shadow rays
- **Recursive Reflections**: Up to configurable depth (default: 3)
- **Simplified Refraction**: See-through objects with relaxed physics
- **Light Attenuation**: Distance-based intensity falloff
- **Epsilon Offsetting**: Prevents self-intersection artifacts

### Performance Considerations
- **Resolution Control**: Adjustable rendering resolution for testing
- **Recursion Limiting**: Max depth prevents infinite loops
- **Epsilon Values**: 1e-4 offset prevents numerical precision issues
- **Vectorized Operations**: NumPy for efficient vector mathematics

### Material System
Each object has comprehensive material properties:
```python
object.set_material(
    ambient=[r, g, b],      # Ambient color coefficient
    diffuse=[r, g, b],      # Diffuse color coefficient
    specular=[r, g, b],     # Specular color coefficient
    shininess=100,          # Specular exponent (1-1000)
    reflection=0.5,         # Reflection amount (0-1)
    refraction=0.0          # Refraction amount (0-1)
)
```

## Usage

### Basic Scene Rendering

```python
from hw3 import render_scene
from helper_classes import *
import numpy as np
import matplotlib.pyplot as plt

# Define objects
sphere = Sphere(center=[0, 0, 0], radius=0.5)
sphere.set_material(
    ambient=[1, 0, 0],
    diffuse=[1, 0, 0],
    specular=[1, 1, 1],
    shininess=100,
    reflection=0.3
)

plane = Plane(normal=[0, 1, 0], point=[0, -1, 0])
plane.set_material(
    ambient=[0.2, 0.2, 0.2],
    diffuse=[0.5, 0.5, 0.5],
    specular=[1, 1, 1],
    shininess=1000,
    reflection=0.5
)

objects = [sphere, plane]

# Define lights
light = PointLight(
    intensity=np.array([1, 1, 1]),
    position=np.array([2, 2, 2]),
    kc=0.1, kl=0.1, kq=0.1
)

lights = [light]

# Set ambient lighting
ambient = np.array([0.1, 0.1, 0.1])

# Set camera position
camera = np.array([0, 0, 3])

# Render
image = render_scene(
    camera=camera,
    ambient=ambient,
    lights=lights,
    objects=objects,
    screen_size=(256, 256),
    max_depth=3
)

# Display
plt.imshow(image)
plt.axis('off')
plt.show()

# Save
plt.imsave('output.png', image)
```

### Creating Custom Meshes

```python
def make_triangle_mesh(vertices, faces, material):
    """
    vertices: list of 3D points
    faces: list of (i, j, k) indices into vertices
    material: dict with ambient, diffuse, specular, etc.
    """
    triangles = []
    for i, j, k in faces:
        tri = Triangle(vertices[i], vertices[j], vertices[k])
        tri.set_material(**material)
        triangles.append(tri)
    return triangles

# Example: Create a cube
vertices = [
    [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],  # back
    [-1, -1, 1],  [1, -1, 1],  [1, 1, 1],  [-1, 1, 1]    # front
]

faces = [
    (0,1,2), (0,2,3),  # back
    (4,5,6), (4,6,7),  # front
    (0,1,5), (0,5,4),  # bottom
    (2,3,7), (2,7,6),  # top
    (1,2,6), (1,6,5),  # right
    (0,3,7), (0,7,4),  # left
]

material = {
    'ambient': [0.5, 0.5, 0.5],
    'diffuse': [0.7, 0.7, 0.7],
    'specular': [1, 1, 1],
    'shininess': 100,
    'reflection': 0.2
}

cube = make_triangle_mesh(vertices, faces, material)
```

### Adjusting Rendering Quality

```python
# Fast preview (for testing)
RENDER_RESOLUTION = (64, 64)

# Normal quality
RENDER_RESOLUTION = (256, 256)

# High quality
RENDER_RESOLUTION = (512, 512)

# Control reflection depth
MAX_DEPTH = 1  # Fast, no reflections
MAX_DEPTH = 3  # Standard
MAX_DEPTH = 5  # High quality, slower
```

## Requirements

```
numpy
matplotlib
```

Install dependencies:
```bash
pip install numpy matplotlib
```

## Algorithm Complexity

### Per-Pixel Complexity

**Best Case (no intersections):**
- O(n) where n = number of objects
- Check all objects, find no intersection

**Average Case (with lighting):**
- O(n × m) where:
  - n = number of objects
  - m = number of lights
- For each light source, test shadow ray against all objects

**Worst Case (with reflections):**
- O(n × m × d) where:
  - n = number of objects
  - m = number of lights
  - d = recursion depth
- Each reflection spawns new ray with full intersection testing

**Total Image:**
- O(w × h × n × m × d) where:
  - w × h = image resolution
  - n = objects
  - m = lights
  - d = max recursion depth

### Optimization Opportunities

Current implementation is intentionally simple for educational purposes. Production ray tracers use:

- **Spatial Acceleration Structures**: BVH, KD-Trees (O(log n) intersection)
- **Packet Tracing**: Process multiple rays together
- **GPU Parallelization**: RTX cores, CUDA
- **Adaptive Sampling**: Focus computation on complex areas
- **Progressive Rendering**: Show preview, refine over time

## Limitations and Future Work

### Current Limitations
- No soft shadows (area lights not implemented)
- Simplified refraction (no Snell's law)
- No anti-aliasing
- No texture mapping
- Single-threaded CPU rendering
- No global illumination

### Potential Extensions
- **Soft Shadows**: Area lights with multiple shadow samples
- **Physical Refraction**: Snell's law with index of refraction
- **Anti-aliasing**: Supersampling or jittered sampling
- **Texture Mapping**: UV coordinates and image textures
- **Normal Mapping**: Per-pixel surface detail
- **GPU Acceleration**: CUDA or OpenGL compute shaders
- **Path Tracing**: Unbiased global illumination
- **Mesh Loading**: Import OBJ/STL files
- **Animation**: Time-based rendering for videos

## References

- **Ray Tracing in One Weekend** - Peter Shirley
- **Physically Based Rendering** - Matt Pharr, Wenzel Jakob, Greg Humphreys
- **Computer Graphics: Principles and Practice** - Foley, van Dam, Feiner, Hughes
- **Phong Reflection Model** - Bui Tuong Phong (1975)



Computer Graphics Course Project

