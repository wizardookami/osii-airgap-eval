# Synthesis of Electrotechnical Research by John Hopkinson

This document synthesizes technical papers by John Hopkinson regarding electrotechnical subjects, specifically focusing on electric lighting, dynamo-electric machinery, alternating currents, induction transformers, and lighthouse optical apparatus [sha256-1f26bc249b69ca1718e5ef65734eefe3c949faa2b5d8d484d54a51ed6a872092].

## 1. Electric Lighting and Arc Efficiency
The conversion of mechanical energy into light involves a process where energy becomes electric current, then heat between carbon electrodes, and finally visible light [sha256-1f26bc249b69ca1718e5ef65734eefe3c949faa2b5d8d484d54a51ed6a872092].

### Arc vs. Incandescent Mechanisms
* **Electric Arc:** Does not follow Ohm's law; potential remains nearly constant regardless of current [sha256-1f26bc249b69ca1718e5ef65734eefe3c949faa2b5d8d484d54a51ed6a872092]. It is highly efficient due to high temperatures, producing significant blue and ultraviolet radiation [sha256-1f26bc249b69ca1718e5ef65734eefe3c949faa2b5d8d484d54a51ed6a872092]. The positive carbon wastes approximately twice as fast as the negative carbon [sha256-1f26bc249b69ca1718e5ef65734eefe3c949faa2b5d8d484d54a51ed6a872092].
* **Incandescent Lamps:** Utilize resistance ($I^2R$) to heat a carbon filament until it radiates light [sha256-1f26bc249b69ca1718e5ef65734eefe3c949faa2b5d8d484d54a51ed6a872092]. Unlike metals, the resistance of a carbon filament diminishes as temperature increases [sha256-1f26bc...].

### Measurement and Efficiency
Measuring arc brightness is difficult due to non-uniform emission and color differences from standard candles [sha256-1f26bc249b69ca1718e5ef65734eefe3c949faa2b5d8d484d54a51ed6a872092]. Hopkinson describes a photometer using a plano-convex lens to reduce intensity for comparison, where the reduction factor is:
$$\frac{I}{I_0} = \frac{1}{n^2} \left( 1 + \frac{a}{2v} \right)$$
[sha256-1f26bc249b69ca1718e5ef65734eefe3c949faa2b5d8d484d54a51ed6a872092]. The horsepower (HP) developed in an arc is calculated as $\text{HP} = \frac{V \times I}{246}$ [sha256-1f26bc249b69ca1718e5ef65734eefe3c949faa2b5d8d484d54a51ed6a872092].

## 2. Dynamo-Electric Machinery
Dynamo machines convert mechanical power into current via a conductor moving in a magnetic field [sha256-1f26bc249b69ca1718e5ef65734eefe3c949faa2b5d8d484d54a51ed6a872092].

### Characteristics and Stability
* **Critical Current:** In machines like the Siemens, a "critical current" exists where EMF reaches approximately two-thirds of its maximum value; below this point, small changes in resistance or speed cause large current fluctuations [sha256-1f26bc249b69ca1718e5ef65734eefe3c949faa2b5d8d484d54a51ed6a872092].
* **Mathematical Modeling:** While empirical formulas like Frohlich’s ($H = \Phi^n$) exist, they may fail near the origin [sha256-1f26bc249ca1718e5ef65734eefe3c949faa2b5d8d484d54a51ed6a872092]. Accurate modeling uses the line integral of magnetic force and the solenoidal condition [sha256-1f26bc249b69ca17