# Molesworth's Pocket-book of Engineering Formula Synthesis

This document synthesizes technical data, mathematical formulas, and practical engineering memoranda derived from *Molesworth's Pocket-book of Engineering Formula* [sha256-30eebec5b93b93d571c1a28590a8ff75fb4fc9c6a616eb43aaf8ba5d09268cb1]. The source material serves as a comprehensive late 19th-century reference for mechanical, civil, electrical, and hydraulic engineering.

## 1. Mathematics, Geometry, and Trigonometry

### Geometric Curves
* **Cycloids:** Classification depends on the tracing point relative to the generating circle:
    * **Curtate cycloid:** Tracing point is beyond the circumference; terminates in nodes.
    * **Common cycloid:** Tracing point is on the circumference; terminates in cusps.
    * **Prolate cycloid:** Tracing point is within the circumference [sha256-30eebec5b93b93d571c1a28590a8ff75fb4fc9c6a616eb43aaf8ba5d09268cb1].
* **Conchoids:** Properties depend on distances $a$ and $b$:
    * If $b < a$, the curve has a node at the centre.
    * If $b = a$, the curve has a cusp at the centre.
    * **First conchoid:** $r^2 = a^2 + 2ar \cos \theta + b^2$
    * **Second conchoid:** $r^2 = a^2 - 2ar \cos \theta + b^2$ [sha256-30eebec5b93b93d571c1a28590a8ff75fb4fc9c6a616eb43aaf8ba5d09268cb1].
* **Quadratrix:** Defined by $A = a \sin \alpha$ and $B = a \sin^2 \alpha$.

### Solids, Volumes, and Polygons
| Solid/Shape | Formula / Property | Variables |
| :--- | :--- | :--- |
| **Cone or Pyramid** | $V = \frac{1}{3} \times \text{Area of base} \times \text{perpendicular height}$ | |
| **Frustum (General)** | $V = \frac{H}{3}(A + a + \sqrt{Aa})$ | $A, a$ = areas of ends; $H$ = height [sha256-30eebec5b93b93d571c1a28590a8ff75fb4fc9c6a616eb43aaf8ba5d09268cb1] |
| **Frustum of Cone** | $V = 0.2618H(D^2 + d^2 + Dd)$ | $D, d$ = diameters; $H$ = height [sha256-30eebec5b93b93d571c1a28590a8ff75fb4fc9c6a616eb43aaf8ba5d09268cb1] |
| **Tetrahedron (Vol)** | $C = \frac{s^3}{6\sqrt{2}}$ | $s$ = side length [sha256-30eebec5b93b93d571c1a28590a8ff75fb4fc9c6a616eb43aaf8ba5d09268cb1] |
| **Regular Polygon Area**| $\frac{\text{Inscribed radius} \times \text{sides} \times \text{side length}}{2}$ | |

* **Polygon Interior Angles:** Hexagon ($120^\circ$), Octagon ($135^\circ$), Decagon ($144^\circ$).
* **Helices/Spirals:** Length $L = \sqrt{W^2 + H^2}$ [sha256-30eebec5b93b93d571c1a28590a8ff75fb4fc9c6a616eb43aaf8ba5d09268cb1].

### Logarithms
* **Components:** The integer is the **characteristic**; the decimal portion is the **mantissa**.
* **Operations:** 
    * **Powers:** Multiply logarithm by $n$.
    * **Roots:** If a negative characteristic is not divisible by the index, add units to both characteristic and mantissa to ensure divisibility.
    * **Proportions:** For $\frac{x}{a} = \frac{b}{c}$, use $\log x = \log a + \log b - \log c$.

## 2. Surveying and Measurement

### Acreage Computation
To calculate acreage, divide the area into triangles. Multiply the base (links) by half the perpendicular (links):
1. Cut off 5 figures to the right; remainder is in rods.
2. Multiply 8 figures by