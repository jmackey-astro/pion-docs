.. _reference-guide:

*********************************
Reference Guide for PION modules
*********************************

.. _ref-microphysics:

Microphysics modules for PION
================================

Microphysics refers to anything happening on the atomic scale relating
to the composition and ionization state of the gas. Examples include
when calculating the mean mass per particle, the gas temperature, the
heating and cooling rates, and chemical kinetics.

PION implements a number of different microphysics classes, starting
from simple heating and cooling prescriptions such as the collisional
ionization equilibrium cooling curves of Sutherland & Dopita (1993),
Wiersma et al. (2009), or the simplified model of Koyama & Inutsuka
(2002). More complicated descriptions are also implemented: the
non-equilibrium ionization of hydrogen (MPv3, MPv5, MPv6, MPv7), and the
non-equilibrium ionization of many elements with the external library
NEMO.

-  mp_only_cooling
-  MPv3
-  MPv5
-  MPv6
-  MPv7
-  NEMO
-  MPv8 (LEGACY, not compiled by default)
-  MPv9 (LEGACY, not compiled by default)

MPv3, MPv5, MPv6, MPv7 and NEMO can be used with more than one ionising
point source.

--------------

The microphysics class to be used is controlled by the parameter
chem_code. Possible options are:

::

   chem_code NONE
   chem_code MPv3
   chem_code MPv5
   chem_code MPv6
   chem_code MPv7
   chem_code NEMO

--------------

Production Modules
--------------------------

mp_only_cooling
^^^^^^^^^^^^^^^^^^

Despite its name, this class includes radiative heating as well as
cooling when some options are selected. It approximates the radiative
cooling properties of the gas as being a function of temperature and
density only (ignoring chemical composition and ionization state) and
uses tabulated functions to get a cooling rate. The same goes for the
heating rate, although it is usually an analytic function. A number of
schemes have been coded controlled by the runtime paramters

::

   chem_code  NONE
   EP_cooling [INTEGER>0]
   EP_chemistry 0

This tells PION not to use a chemistry module, but to include a
radiative heating and cooling module. The integer value tells PION which
heating and cooling routines to use:

-  **Case 1**: Non-equilibrium ionization (NEQ) tabulated cooling curve
   by `Sutherland & Dopita
   (1993) <https://scixplorer.org/abs/1993ApJS...88..253S/abstract>`__,
   from file pk6ff75.neq.
-  **Case 2**: Heating and cooling according to the analytic
   prescription by `Koyama & Inutsuka
   (2002) <https://scixplorer.org/abs/2002ApJ...564L..97K/abstract>`__,
   with typo corrections following `Vasquez-Semadeni et al.
   (2007) <https://scixplorer.org/abs/2007ApJ...657..870V/abstract>`__.
-  **Case 3**: Collisional ionization equilibrium (CIE) tabulated
   cooling curve by `Dalgarno & McCray
   (1972) <https://scixplorer.org/abs/1972ARA%26A..10..375D/abstract>`__.
-  **Case 4**: CIE tabulated cooling curve by `Sutherland & Dopita
   (1993) <https://scixplorer.org/abs/1993ApJS...88..253S/abstract>`__,
   from file m-00.cie.
-  **Case 5**: As case 4, but including photoionization heating assuming
   hydrogen is kept fully ionized, so that every recombination is
   followed instantly by a photoionization that inputs 5 eV of thermal
   energy to the plasma. This is appropriate for an HII region ionized
   by an O star, except that the CIE cooling function has the wrong
   cooling rates at about 10000 K (for HII regions) because it doesn’t
   assume H,C,N,O are photoionized.
-  **Case 6**: Similar to case 5, except that it uses a newer CIE
   cooling function by `Wiersma et al.
   (2009) <https://scixplorer.org/abs/2009MNRAS.393...99W/abstract>`__.
   This has weaker cooling than SD93 by about a factor of 2 at the peak
   of the cooling curve, and has the same problems with consistency as
   case 5.
-  **Case 7**: Similar to case 4, except that it uses a newer CIE
   cooling function by `Wiersma et al.
   (2009) <https://scixplorer.org/abs/2009MNRAS.393...99W/abstract>`__.
-  **Case 8**: Same as case 6, but with additional cooling associated
   with a photoionized plasma at temperatures of about 5000-20,000 K,
   assuming that H and He are always ionized at any temperature. It uses
   the CIE cooling from metals only (subtracting out the H and He
   cooling) from `Wiersma et al.
   (2009) <https://scixplorer.org/abs/2009MNRAS.393...99W/abstract>`__,
   adds thermal bremsstahlung from H and He, and forbidden line cooling
   from photoionized C,N,O from `Henney et al.
   (2009) <https://scixplorer.org/abs/2009MNRAS.398..157H/abstract>`__.
   To avoid double counting, we take the maximum of the WSS09 metal-line
   cooling rate and the Henney et al. forbidden-line cooling rate.
-  **Case 9**: CIE cooling of a mixture of solar gas and the wind of a
   WC Wolf-Rayet star, for colliding-wind binaries, following `Eatson et
   al. (2022) <https://scixplorer.org/abs/2022MNRAS.516.6132E/abstract>`__.
   The WC gas has mass fractions :math:`[X,Y,Z]=[0,0.55,0.45]`, with all
   metals as carbon.  The fraction of WC gas in a cell is the value of
   the first tracer whose name contains ``WIND``.  The gas is taken to
   be fully ionised, and the mean masses per particle and per electron
   (for the temperature and the electron density) are those of the
   mixture.

Cases 5 and 6 should not be used because they are inconsistent and
better alternatives are available (cases 7 and 8).

**Publications**

- Cases 7 and 8 were used in `Mackey et al. (2012) <https://scixplorer.org/abs/2012ApJ...751L..10M/abstract>`__ to study bow shocks around Betelgeuse.
- Case 8 was used by `Green et al. (2019) <https://scixplorer.org/abs/2019A%26A...625A...4G/abstract>`__ for simulating the bow shock nebula `NGC 7635 <https://en.wikipedia.org/wiki/NGC_7635>`__.


.. _ref-mpv3:

MPv3
^^^^^^^^^^^^^^^^^^

This class uses an integration scheme such that photon transmission
through the cell (calculated via raytracing) does not have to be
integrated with the rate and energy equations. The ionization fraction
of hydrogen is followed in a non-equilibrium time-integration, including
photo-ionization, collisional ionization, and radiative recombination.
The ionization state of He,C,N,O are assumed to follow H (although there
is a compile-time flag to keep He neutral if needed), so that the
electron fraction can include electrons from He, and so that
forbidden-line cooling from C,N,O can be calculated in a
semi-self-consistent way.

-  It uses multi-frequency photoionisation including spectral hardening
   with optical depth, using the method outlined in Frank & Mellema
   (1994,A&A,289,937), and updated by Mellema et al. (2006,NewA,11,374).
-  It uses the Hummer (1994,MN,268,109) rates for radiative
   recombination and its associated cooling, and Bremsstrahlung cooling.
-  For collisional ionisation the function of Voronov (1997,ADNDT,65,1)
   is used.
-  Collisional excitation of neutral H, table from Raga, Mellema,
   Lundqvist (1997,ApJS,109,517), using data from Aggarwal (1993).
-  Various formulae from Henney et al. (2009,MN,398,157) are used for
   cooling due to collisional excitation of photoionised O,C,N (eq.A9),
   collisional excitation of neutral metals (eq.A10), and the Wiersma et
   al (2009) CIE metals-only curve.
   The max of the Wiersma et al. curve and the Henney et al. functions
   is taken, to avoid double counting. For neutral gas heating and
   cooling rates from Wolfire et al. (2003) are used.
-  Photoheating from ionisation is discussed above. Cosmic ray heating
   will use a standard value, X-ray heating is ignored. UV heating due
   to the interstellar radiation field (ISRF) uses a standard value
   (unattenuated), using e.g. Henney et al. eq.A3, if requested. UV
   heating from the star uses the same equation, but with the optical
   depth from the source (using a total H-nucleon column density) used
   to attenuate the radiation.

The integration method uses the CVODES solver from the SUNDIALS package
by (Cohen, S. D., & Hindmarsh, A. C. 1996, Computers in Physics, 10,
138) available from https://computation.llnl.gov/ The method chosen is
backwards differencing (i.e. implicit) with Newton iteration.

It requires the following run-time parameters:

::

   chem_code     MPv3
   ntracer       1   # or >1 if there are other tracer variables needed
   Tracer000     H1+ # This allocates tracer 0 to the ionized H fraction

   EP_raytracing         1
   EP_phot_ionisation    1
   EP_cooling            1
   EP_chemistry          1
   EP_coll_ionisation    1
   EP_rad_recombination  1
   EP_update_erg         1
   EP_MP_timestep_limit  1 
   EP_Min_Temperature    50.0  # or some appropriate value
   EP_Max_Temperature    1.0e9 # or some appropriate value
   EP_Hydrogen_MassFrac  0.73  # or some appropriate value
   EP_Helium_MassFrac    0.27  # or some appropriate value
   EP_Metal_MassFrac     0.014 # or some appropriate value

**Equilibrium ionisation.**
MPv3, MPv5, MPv6 and MPv7 can calculate the equilibrium ionisation of hydrogen: the ionised fraction at which ionisation and recombination balance, at fixed internal energy (pressure) and in the radiation field of the ionising sources.
This is used by two parameters, which need ``EP_chemistry 1``:

+ ``WIND_[i]_equilibrium 1`` sets the H\ :sup:`+` fraction of a stellar wind to its equilibrium value just outside the wind region, in the unattenuated radiation of the radiation sources attached to the same star, as for NEMO (see :ref:`ref-nemo`).
  It is recalculated when the wind or the star's radiation changes, so use it for evolving stars (see :ref:`evolving-stars`).
  Without it, the wind's H\ :sup:`+` fraction is the value of ``WIND_[i]_TR[n]``.
+ ``EP_MP_init_equilibrium 1`` brings every cell to its equilibrium ionisation at the start of a simulation (see :ref:`ref-nemo`).
  HII regions without a stellar wind do not need it: the gas starts out of equilibrium, but nothing keeps pushing it away from equilibrium, as a wind does by bringing fresh gas into the domain.

MPv6 and MPv7 have ad hoc thermal models (MPv7 is a two-temperature isothermal model, and has no collisional ionisation), so their equilibrium follows from those models.

.. versionadded:: 3.0.0-dev.2
   Equilibrium ionisation for MPv3, MPv5, MPv6 and MPv7.

.. versionchanged:: 3.0.0-dev.2
   The H\ :sup:`+` fraction of a wind is no longer set from ``WIND_[i]_temp`` (neutral below 10\ :sup:`4` K, ionised above 1.5 :math:`\times` 10\ :sup:`4` K): it is ``WIND_[i]_TR[n]``, or the equilibrium value with ``WIND_[i]_equilibrium 1``.

**Publications**

This class was used:

-  for studying HII regions in `Mackey et al.
   (2013) <https://scixplorer.org/abs/2013MNRAS.436..859M/abstract>`__;
-  for studying shells around supergiants in `Szecsi et al.
   (2018) <https://scixplorer.org/abs/2017arXiv171104007S/abstract>`__.


MPv5
^^^^^^^^^^^^^^^^^^

This class is for modelling photoevaporation of dense molecular clouds.
The file inherits from MPv3, and instead of the Wolfire et al. (2003)
neutral gas heating/cooling rates, it uses the Henney et al. (2009)
molecular cooling rate and heating rates. So the only significant
difference is in the treatment of non-ionized gas as being molecular
instead of atomic.

It requires the same run-time parameters as MPv3, except we should set:

::

   chem_code     MPv5

**Publications**

This module was used for studying stellar wind bubbles within HII
regions around massive stars in:

-  `Mackey, Gvaramadze et al.
   (2015) <https://scixplorer.org/abs/2015A%26A...573A..10M/abstract>`__,
-  `Mackey, Castro et al.
   (2015) <https://scixplorer.org/abs/2015A%26A...582A..24M/abstract>`__,
-  `Mackey, Haworth et al.
   (2016) <https://scixplorer.org/abs/2015arXiv151206857M/abstract>`__, and
-  `Gvaramadze, Mackey et al.
   (2017) <https://scixplorer.org/abs/2017MNRAS.466.1857G/abstract>`__.

MPv6
^^^^^^^^^^^^^^^^^^

This class is for running the cosmological radiative transfer test
problems I `(Iliev et al.,2006,MNRAS,371,1057) <https://scixplorer.org/abs/2006MNRAS.371.1057I/abstract>`__
and II `(Iliev et al.,2009,MNRAS,400,1283) <https://scixplorer.org/abs/2009MNRAS.400.1283I/abstract>`__.
It has been used for testing the ionizing radiative transfer code
modules of PION.

The file inherits from mpv3, and instead of the Wolfire et al. (2003)
and Henney et al. (2009) heating/cooling rates, it uses pure atomic
hydrogen heating/cooling, and also sets the He and metal abundances to
zero (hardcoded) regardless of the settings in the parameterfile.


MPv7
^^^^^^^^^^^^^^^^^^

This class is for running calculations with a simple two-temperature
isothermal equation of state, where T is a constant low value when gas
is neutral, and a constant high value when ionised, and linearly
interpolated for partial ionisation.

The file inherits from mpv3, and instead of the Wolfire et al. (2003)
and Henney et al. (2009) heating/cooling rates, it sets the temperature
based on Hydrogen ion fraction. This is appropriate for dense and
metal-rich gas, where thermal equilibrium is a good approximation.

**Publications**

-  This class was used in `Mackey, Mohamed et al.
   (2014) <https://scixplorer.org/abs/2014Natur.512..282M/abstract>`__ for
   studying shells around red supergiants.
-  Also used for the `StarBench project (Bisbas et al., 2015) <https://scixplorer.org/abs/2015MNRAS.453.1324B/abstract>`__, and related work.

.. _ref-nemo:

NEMO
^^^^^^^^^^^^^^^^^^

NEMO (Non-Equilibrium Multi-ion mOdule) follows the non-equilibrium
ionisation of all ionisation stages of H, He, C, N, O, Ne, Si, S and Fe,
for arbitrary element abundances, together with the heating and cooling
of the gas. It is described in `Mathew et al. (2025)
<https://scixplorer.org/abs/2025A%26A...695A..73M/abstract>`__. The
processes included are collisional ionisation, radiative recombination,
charge exchange, cosmic-ray ionisation, and photoionisation by ionising
point sources, using 15 photon-energy bins from 7.9 to 77 eV. The rate
equations are integrated with CVODE.

**Installing NEMO**

NEMO is an external library (`gitlab <https://gitlab.git.nrw/jmackey1/nemo>`__,
`github <https://github.com/jmackey-astro/nemo>`__), and PION needs
NEMO version 1.3 or later. Install it (e.g. into ``~/.local``), and then
compile PION with ``-DPION_NEMO=ON``, with the installation directory in
``CMAKE_PREFIX_PATH``:

.. code-block:: bash

  $ git clone https://github.com/jmackey-astro/nemo.git
  $ cd nemo
  $ cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=mpicxx \
      -DCMAKE_INSTALL_PREFIX="$HOME/.local"
  $ cmake --build build -j 4
  $ cmake --install build
  $ cd ../pion
  $ cmake -S . -B build [other options] -DPION_NEMO=ON -DCMAKE_PREFIX_PATH="$HOME/.local"

PION links NEMO as a static library, so after updating NEMO, install it
again and recompile PION.

**Species (tracers)**

NEMO is selected with ``chem_code NEMO`` and ``EP_chemistry 1``. The
elements and ions are passive tracers, set in the parameter file with
``ntracer`` and ``Tracer000``, ``Tracer001``, etc.:

-  Element mass fractions are named ``X_`` followed by the element, e.g.
   ``X_H``, ``X_He``, ``X_C``.
-  Ions are named after the element (the neutral atom, e.g. ``H``,
   ``He``, ``C``), followed by the charge for ionised species: ``He1+``,
   ``C1+``, ``C2+``, etc.
-  For each element, list the ions from the neutral atom up to the
   second-highest ionisation stage. The fully ionised stage (e.g.
   ``H1+``, ``He2+``) is not a tracer: NEMO calculates it from the
   element mass fraction and the other ions.
-  Elements must be listed in order of increasing atomic number, and the
   ions in order of increasing atomic number and charge.
-  The element mass fractions must add up to exactly 1, and for each
   element the ion mass fractions must not add up to more than the
   element mass fraction.
-  Other tracers (e.g. a wind tracer) can be included; NEMO ignores
   tracers whose names are not elements or ions.

For example, a gas of H, He and O (mass fractions 0.70, 0.29 and 0.01),
fully neutral:

::

   chem_code  NEMO
   ntracer    15
   Tracer000  X_H
   Tracer001  X_He
   Tracer002  X_O
   Tracer003  H
   Tracer004  He
   Tracer005  He1+
   Tracer006  O
   Tracer007  O1+
   Tracer008  O2+
   Tracer009  O3+
   Tracer010  O4+
   Tracer011  O5+
   Tracer012  O6+
   Tracer013  O7+
   Tracer014  Wind     # not used by NEMO

The initial values of the tracers are set by the initial-conditions
setup, e.g. ``UNIFORM_ambTR0`` to ``UNIFORM_ambTR14`` for ``ics
Uniform``, with ``InitIons LEAVE``. Here these would be 0.70, 0.29 and
0.01 for the elements, the same values for the neutral atoms ``H``,
``He`` and ``O``, and 0 for all of the ions. For stellar-wind sources the
tracer values in the wind are set with ``WIND_[i]_TR[n]``. The NEMO
repository has a program (``examples/wind-ionisation``) that calculates
equilibrium ion fractions for these from the radiation of the star.

The test problem ``test/ci-inputs/params_HII40_NEMO_n032.txt`` in PION
is a complete example, with all 9 elements.

**Physics options**

The ``EP_`` parameters switch on the processes in NEMO:

=============================  ===========================================================
Parameter                      Effect
=============================  ===========================================================
``EP_cooling``                 Radiative cooling of the gas (0 or 1).
``EP_coll_ionisation``         Collisional ionisation (0 or 1).
``EP_rad_recombination``       Radiative recombination (0 or 1).
``EP_charge_exchange``         Charge exchange (0 or 1); needs ``EP_coll_ionisation 1``.
``EP_cr_ionisation``           Cosmic-ray ionisation (0 or 1); needs
                               ``EP_coll_ionisation 1``.
``EP_phot_ionisation``         Photoionisation by the radiation sources (0 or 1); needs
                               ``EP_raytracing 1``.
``EP_onthespot_radiation``     On-the-spot approximation for the diffuse radiation from
                               recombinations (0 or 1).
``EP_update_erg``              Update the gas energy with the heating and cooling rates
                               (1), or keep the temperature fixed (0).
``EP_MP_timestep_limit``       How NEMO limits the timestep.  Required, with no
                               default: 0 = no limit; 1 = the fraction of every ion in
                               its element may change by at most 0.1 in a step;
                               5 (recommended, NEMO 1.5 or later) = limits the change
                               in a step of the ion fractions of the abundant elements
                               and of the internal energy, so that trace elements do
                               not set the timestep.  5 usually allows longer steps
                               than 1 for the same result (see the examples,
                               :ref:`example-nemo`).  Other values stop PION with an
                               error.
``EP_MP_dt_shock``             1: no limit on the change of internal energy (in
                               ``EP_MP_timestep_limit 5``) in cells of shocks that cool;
                               see "Timestep in shocks" below.  Default 0.  Needs
                               ``EP_MP_timestep_limit 5``.
``EP_Min_Temperature``         Minimum gas temperature (K).
``EP_Max_Temperature``         Maximum gas temperature (K).
``EP_nemo_reltol``             Relative tolerance of the CVODE integration (e.g.
                               ``1.0e-6``).
``EP_nemo_abstol``             Absolute tolerance of the CVODE integration for the mass
                               fractions (e.g. ``1.0e-12``).
``EP_nemo_minerg``             Absolute tolerance of the CVODE integration for the
                               internal energy (e.g. ``1.0e-20``).
``EP_MP_init_equilibrium``     1: at the start of a simulation (not a restart), bring
                               every cell to its equilibrium ionisation in the radiation
                               field, at fixed pressure, alternating with ray-tracing
                               until no ion fraction changes by more than 1e-5 (the
                               first pass is optically thin).  Default 0.  NEMO (1.6
                               or later), MPv3 and MPv5-7 (see :ref:`ref-mpv3`).
=============================  ===========================================================

**Timestep in shocks.**
Shocks are spread over a few cells by the numerical scheme, so the cells
in a shock hold a mixture of cold upstream and hot shocked gas.  Such a
mixture can cool much faster than the gas on either side, and with
``EP_MP_timestep_limit 5`` the limit on the change of internal energy in
these few cells can set the timestep of the whole grid, far below the
hydrodynamic (CFL) step (in colliding-wind simulations of WR 140 by about
a factor of 10).  With ``EP_MP_dt_shock 1`` (or ``dt_shock=1`` on the
command line, e.g. on a restart) the cells that pass the first test of
the shock finder (converging flow, gradients of temperature and density
in the same direction, and a ratio of at least 1.2 between the total
pressures of the two neighbours along some axis) get NEMO's timestep
without this energy limit if their gas cools.  The species limits stay,
and so does the energy limit in photoheated cells (e.g. at R-type
ionisation fronts).  The test is made in the timestep calculation from
the current state, so the shock finder need not be switched on, and a
restart takes the same steps as a continuous run.

This saves time, but makes the operator-splitting error at the shocks
larger: in the test ``nemo-dt-shock`` (colliding H and He streams at
:math:`\pm` 300 km/s, see :ref:`tests`) the run takes 0.7 times the
steps, and its L1 error in the density, against a run at CFL 0.1 without
the option, is 0.85% instead of 0.18%.  In a WR 140 simulation (2D, 6
levels) it halved the number of steps and the run time; the density,
velocity and pressure changed by less than :math:`10^{-5}`, Fe XXV
(:math:`\mathrm{Fe}^{24+}`) by :math:`5\times10^{-4}` and O VII
(:math:`\mathrm{O}^{6+}`) by 2-4% on the finer levels.  Check such
differences for the quantities of interest before using it in
production runs.  Other microphysics modules (and NEMO with
``EP_MP_timestep_limit`` 0 or 1) have no energy limit, and PION stops
with an error if ``EP_MP_dt_shock`` is set with them.

.. versionadded:: 3.0.0-dev.10
   ``EP_MP_dt_shock`` and ``dt_shock=``; needs NEMO 1.10.

**Equilibrium ion fractions in winds.**
``WIND_[i]_equilibrium 1`` sets the ion fractions of a stellar wind
(the wind's ion tracers, not its element abundances) to their equilibrium
values just outside the wind region, at the wind's density and pressure
there, in the unattenuated radiation of the radiation sources attached to
the same star (see :ref:`parameter-winds`).  They are recalculated when
the wind or the star's radiation changes, e.g. for an evolving star
(see :ref:`evolving-stars`).  Without it, the ion fractions are the
``WIND_[i]_TR[n]`` values.  This also works with MPv3 and MPv5-7 (see
:ref:`ref-mpv3`).

``WIND_[i]_equilibrium 2`` (NEMO only) also sets the temperature of the
wind region.  With 1, the wind cells keep the temperature of the wind
model (adiabatic expansion from the star's effective temperature, which
can be 100-200 K in a dense wind), and the gas is heated or cooled
within a few cells of the wind boundary.  This can set a short,
oscillating timestep.  With 2, PION checks whether gas starting at the
wind's temperature (at least ``EP_Min_Temperature``) gets 90% of the way
to thermal equilibrium (heating equal to cooling) within the time it
takes the wind to flow from the star to the boundary of the wind region.
If it does, the wind cells are given the equilibrium temperature; if
not (e.g. a neutral wind without heating, or a wind boundary far from
the star), the ion fractions are as with 1 and the temperature is at
least ``EP_Min_Temperature``.  The temperature is recalculated together
with the ion fractions.

.. versionadded:: 3.0.0-dev.4
   ``WIND_[i]_equilibrium 2``.

**Compton cooling.**
With ``EP_compton_cool 1``, NEMO calculates the Compton cooling (and
heating) of the electrons from the radiation of its ionising sources
that reaches each cell, not from the stars with winds as the other
microphysics modules do.  It therefore needs ``EP_phot_ionisation 1``
and at least one ionising source; otherwise PION stops with an error.

.. versionchanged:: 3.0.0-dev.3
   PION needs NEMO 1.9 or later, for the two-temperature model (see
   :ref:`ref-two-temperature`) and Compton cooling.

.. versionchanged:: 3.0.0-dev.10
   PION needs NEMO 1.10 or later, for ``EP_MP_dt_shock``.  NEMO 1.10 also
   changes results: it uses the collisional ionisation rates of
   Urdampilleta et al. (2017) and the recombination rates of
   :math:`\mathrm{Fe}^{1+}` to :math:`\mathrm{Fe}^{11+}` from CHIANTI 11
   (which change the ionisation of Fe at :math:`10^5` to
   :math:`4\times10^6` K), and an analytic Jacobian for CVODE.

**Radiation sources**

NEMO uses ionising point sources (``RT_src_type_[i] 1``) whose spectrum
is calculated from the stellar effective temperature (``RT_Tstar____[i]``)
and radius (``RT_Rstar____[i]``). The spectrum is chosen with
``RT_effect___[i]``:

-  ``7``: ATLAS model atmospheres (3.5 – 49 kK);
-  ``8``: PoWR model atmospheres of WC Wolf-Rayet stars (40 – 200 kK);
-  ``9``: PoWR model atmospheres of WNE Wolf-Rayet stars (32 – 200 kK);
-  ``10``: blackbody (3.5 – 100 kK);
-  ``11``: PoWR model atmospheres of WNL Wolf-Rayet stars with surface
   hydrogen mass fraction 0.5 (25 – 100 kK);
-  ``12``: PoWR model atmospheres of WNL Wolf-Rayet stars with surface
   hydrogen mass fraction 0.2 (25 – 100 kK).

``RT_Nbins____[i]`` must be ``15``, the number of energy bins in NEMO.
An effective temperature outside the range of the chosen table is
clamped to the table's edge, with a warning.
For a source attached to a star with an evolution table, the luminosity,
temperature and radius follow the table, and its SED column changes the
spectrum, e.g. from an O star to a Wolf-Rayet star
(see :ref:`evolving-stars`). If the luminosity ``RT_strength_[i]`` differs by more than 5% from
:math:`4\pi R^2\sigma T^4`, NEMO uses :math:`4\pi R^2\sigma T^4` instead.
There can be more than one ionising source: NEMO adds up their
photoionisation and heating rates.

**Logging**

With ``redirect=PATH`` on the command line (see :ref:`command-line-logs`),
the messages from the CVODE solver in NEMO are written to a separate file,
``PATH_<rank>_sundials.log``, on the MPI processes that write a log, and
only if there are any.

**Publications**

-  `Mathew et al. (2025) <https://scixplorer.org/abs/2025A%26A...695A..73M/abstract>`__:
   description of NEMO.

.. _ref-two-temperature:

Two-temperature model
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Behind fast shocks (colliding stellar winds, supernova remnants) the ions
are heated much more than the electrons, and the electrons reach the ion
temperature only through Coulomb collisions, which can take longer than
the cooling time or the flow time.  The cooling, the collisional rates and
the X-ray emission depend on the electron temperature :math:`T_e`, not
on the ion temperature :math:`T_i`.

With ``EP_two_temperature 1``, PION follows :math:`T_e` with one tracer,
``Te_T``, the ratio :math:`T_e/T`, where :math:`T` is the temperature
from the gas pressure, :math:`p = nkT`, with :math:`n` the number
density of all particles.  The ion temperature follows from
:math:`nT = n_eT_e + n_iT_i`.  ``Te_T`` is 1 when electrons and ions have
the same temperature and less than 1 when the electrons are cooler, and
it does not change in adiabatic flow.  The tracer must be in the list of
tracers; give it the value 1 in the initial conditions and in stellar
winds (``WIND_[i]_TR[n]``), unless the gas starts out of equilibrium.

The model has three parts:

+ **Electron heating at shocks.**  At the start of each step, a shock
  finder looks for shocked cells and measures the shock speed (from the
  jumps of mass and normal momentum, for hydrodynamics and MHD) and the
  Mach number (fast magnetosonic).  Behind shocks with a Mach number of
  at least ``EP_2T_Mach_min`` (default 2), ``Te_T`` is set from the
  ratio :math:`\beta_0 = T_e/T_i` immediately behind the shock, chosen
  with ``EP_2T_shock_heating``:

  -  0: equal temperatures (``Te_T`` is not changed at shocks);
  -  1: minimal heating, i.e. only adiabatic compression of the
     electrons;
  -  2: :math:`\beta_0` = ``EP_2T_beta0``;
  -  3 (default): `Ghavamian et al. (2007)
     <https://scixplorer.org/abs/2007ApJ...654L..69G/abstract>`__,
     :math:`\beta_0 = 1` for shock speeds below ``EP_2T_vcrit``
     (default 400 km/s) and :math:`(v_\mathrm{crit}/v_\mathrm{sh})^2`
     above it.

  The electrons are never colder than adiabatic compression of the
  pre-shock electrons makes them.
+ **Coulomb collisions** transfer energy from the ions to the electrons,
  at the rate of the NRL Plasma Formulary (``EP_2T_coulomb 1``, the
  default; 0 only for tests).
+ **Microphysics at** :math:`T_e`: cooling, Compton cooling (``EP_compton_cool``) and,
  with MPv3, MPv5 and NEMO, the collisional ionisation and recombination
  rates act on the electrons and use :math:`T_e`.

It works with:

+ ``mp_only_cooling`` (``chem_code NONE`` with ``EP_cooling`` > 0): the
  gas is taken to be fully ionised (solar composition, or the solar-WC
  mixture of ``EP_cooling 9``);
+ MPv3 and MPv5: electrons produced by ionisation start with no thermal
  energy, and collisions with hydrogen atoms use :math:`T_i`;
+ NEMO (1.9 or later): the electron energy is integrated with the ion
  fractions; charge exchange uses :math:`T_i`.

Other microphysics modules stop with an error.  Some cells are treated
as one-temperature gas: with MPv3, MPv5 and NEMO, cells cooler than
:math:`5\times10^4` K or mostly neutral; with ``mp_only_cooling`` and
NEMO, cells in which the electrons and ions reach the same temperature
in less than 3% of the step and of the cooling time.  The model assumes the
same adiabatic index for electrons and ions, and PION warns if ``GAMMA``
is not 5/3.

``EP_shock_output 1`` writes the shock speed and Mach number of the
shocked cells to the snapshots (variables ``ShockSpeed`` and
``ShockMach``); it can also be used without the two-temperature model.

The ctests ``two-temperature`` and ``two-temperature-nemo`` (see
:ref:`tests`) run the model: the relaxation of the electron temperature
in uniform gas, a stationary 2000 km/s shock, and colliding winds on 3
levels.  Their parameter files are ``test/ci-inputs/params_2T_*.txt``.
The scripts in ``tools/two_temperature/`` of the PION repository compare
these runs with analytic solutions (see their ``README.md``).

.. versionadded:: 3.0.0-dev.3
   ``EP_two_temperature``, ``EP_2T_shock_heating``, ``EP_2T_beta0``,
   ``EP_2T_vcrit``, ``EP_2T_Mach_min``, ``EP_2T_coulomb`` and
   ``EP_shock_output``.

Legacy Modules
------------------

MPv8
^^^^^^^^^^^^^^^^^^

This class is for running calculations with a simple heating and cooling
prescription for photoionization calculations in the StarBench Workshop
test problems. The class inherits from MPv3, and instead of the Wolfire
et al. (2003) and Henney et al. (2009) heating/cooling rates, it uses a
much simpler prescription based on non-equilibrium heating and an
ad-hoc, density-dependent cooling timescale. It offers few advantages
over MPv7 and is considered to be legacy code: it is only compiled if
``LEGACY_CODE`` is defined in the PION source code.

MPv9
^^^^^^^^^^^^^^^^^^

.. warning::

   MPv9 has not been used since 2014, and would need testing to verify
   that it still works. It is not compiled: it is only compiled if
   ``EXCLUDE_HD_MODULE`` is not defined (in
   ``source/defines/functionality_flags.h``), and at present it does not
   compile. It uses H. Dhanoa's metal-free chemistry solver
   (``source/contrib/HD_MetalFree*``), which uses the SUNDIALS 2 interface
   of CVODE, and MPv9 itself uses older PION interfaces. Both need to be
   updated before MPv9 can be used again.

Microphysics class for low metallicity gas at high redshift, as
described in `Dhanoa, Mackey & Yates
(2014) <https://scixplorer.org/abs/2014MNRAS.444.2085D/abstract>`__. This was
used for studying the chemistry and thermodynamics of metal-free gas in
the early universe, following the non-equilibrium chemistry of hydrogen,
helium and deuterium. The chemistry solver was written by Harpreet Dhanoa.

**Publications**

-  `Dhanoa, Mackey & Yates
   (2014) <https://scixplorer.org/abs/2014MNRAS.444.2085D/abstract>`__

The older classes MPv0, MPv1, MPv2 and MPv4 have been removed from PION.


.. _ref-boundary-conditions:

Boundary Conditions
========================

Boundary conditions are a key component of any grid-based code for fluid
dynamics. PION implements a number of boundary conditions, listed below.
Many of them are used exclusively for certain test problems and are not
for general use (e.g. DMR and DMR2 are only for the Double Mach
Reflection test problem).

External Boundary Conditions (governing flow onto or off the grid
boundary):

-  ``periodic``
-  ``outflow or zero-gradient``
-  ``one-way-outflow``
-  ``inflow``
-  ``reflecting``
-  ``fixed``
-  ``equator-reflect``
-  ``DMR``
-  ``SB1``

Internal Boundary Conditions (governing sources or sinks of mass/energy)

-  ``stellar-wind``
-  ``jet``
-  ``DMR2``
-  ``RadShock``
-  ``RadShock2``


General-purpose boundary conditions
------------------------------------------------------

Periodic boundaries: “periodic”
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Along a given dimension, both boundaries of the grid can be set to have
the solution be periodic, using the boundary type “periodic”. This means
that there are an infinite number of copies of the domain along this
coordinate dimension or, alternatively, that gas flowing out of one side
of the domain will wrap around and flow back into the other side.

Zero-gradient boundaries: “outflow” or “zero-gradient”
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

This assumes that all flow quantities have zero gradient moving off the
domain, so that each boundary cell will have the same state vector as
the edge cell.

An exception is the for the Psi field of the GLM divergence cleaning
algorithm, for which the first layer of boundary cells have a value
corresponding to the first layer of grid cells multiplied by -1, and the
second layer corresponding to the second layer of grid cells multiplied
by -1.

Absorbing/outflow boundaries: “one-way-outflow”
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

This is the same as the zero-gradient boundary, except that it does not
allow boundary cells to have velocities corresponding to inflow. It is
sometimes called a “diode” boundary because it allows gas to flow freely
only in one direction. In PION the normal component of velocity is set
to zero if a zero-gradient boundary would have inflowing gas (another
option is to switch to reflecting, but this is not done in PION).

The Psi field of the GLM divergence cleaning algorithm is treated as in
zero-gradient boundaries

Reflecting boundaries: “reflecting”
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Here the boundary is treated as a reflecting wall, so that the normal
component of velocity is a reflection of the grid values, but with the
sign reversed. The boundary is assumed to allow slipping, so the
tangential velocity of the boundary cells is a reflection of the grid
values with the sign unchanged.

For the magnetic field components, the same rules apply as to the
velocity, i.e. a normal magnetic field coming out of the reflecting wall
is not allowed. To allow a normal component, use the “equator-reflect”
boundaries instead.


Axisymmetric boundaries: “axisymmetric”
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

These only work for 2D cylindrically symmetric calculations in the :math:`z-R` plane.
They are the same as reflecting boundaries except that the third :math:`\theta` component of the velocity and magnetic field change sign across :math:`R=0`, to account for the rotational symmetry.
This has no effect on the flow dynamics for hydrodynamics because the flux across the symmetry axis is zero by definition, but is important for the calculation of :math:`\nabla \cdot\mathbf{B}` for divergence cleaning in MHD simulations.

Inflow boundaries: “inflow”
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Here a certain inflow state is imposed all along the boundary and this
remains fixed for the whole simulation.

The state is that of the grid cells next to the boundary at the start of the simulation.
Since 3.0.0-dev.10 it is stored in the header of every snapshot (``inflow_state_XP`` for the XP boundary, etc.), so a restart does not change it.
In older versions (since July 2023) the boundary copied the current state of the neighbouring grid cells, so the inflow changed if a shock or a wind reached the boundary.
PION still does this, with a warning, in two cases:

-  if the initial state is not uniform along the boundary, because only one state is stored for each boundary;
-  if a snapshot from an older version is restarted.

Fixed boundaries: “fixed”
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

This is basically the same as the inflow boundary, except that the
velocity of the gas can be zero, or corresponding to outflow.

Stellar wind boundary: “stellar-wind”
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

This is an internal boundary condition, setting up a radially expanding
wind within a certain radius of a point, where a star exists. It is a
mass, momentum, and energy source on the grid, and it works in 1D, 2D,
and 3D. It is switched on by setting the parameter WIND_NSRC to an
integer value greater than zero.

2D simulations in Cartesian geometry assume a line source and not a point
source.  This means the density falls off as 1/r, so such a simulation is only
suitable for testing code.

For moving stars, a file "trajectory.txt" is created in the current working
directory and the trajectory of the stars is saved there, with a line being
written every 10 times the star's position is updated.  When a simulation is
stopped and restarted, this file is appended to, and a blank line followed by
the header line is inserted to indicate that the simulation was restarted.


Example parameters for a wind source:

::

   WIND_NSRC 1
   WIND_0_pos0  0.0e18     # cm
   WIND_0_pos1  0.0e18     # cm
   WIND_0_pos2  0.0e18     # cm
   WIND_0_velocity0          0.0 # cm/s
   WIND_0_velocity1          0.0 # cm/s
   WIND_0_velocity2          0.0 # cm/s
   WIND_0_radius 2.4688e17 # Radius of wind boundary (cm)
   WIND_0_type   0         # type of wind (constant=0, evolving=1)
   WIND_0_mass   10.0      # stellar mass in Msun
   WIND_0_mdot   1.73e-6   # Msun per year
   WIND_0_vinf   2500.0    # km/s
   WIND_0_vrot   200.0     # equatorial surface rotation velocity km/s
   WIND_0_temp   1.0e4     # K
   WIND_0_Rstr   2.0e12    # Radius of star (cm)
   WIND_0_Bsrf   1.0       # surface magnetic field in Gauss
   WIND_0_TR0 1.0          # values of any tracer variables
   WIND_0_TR1 0.0
   WIND_0_TR2 0.0
   WIND_0_TR3 0.0
   WIND_0_TR4 0.0
   WIND_0_evofile NOFILE   # data file for evolving wind
   WIND_0_t_offset   0.0   # offset between evolutionary time and simulation time
   WIND_0_t_scalefac 1.0   # Accelerates evolution by this factor (for MS phase)
   WIND_0_updatefreq 1.0   # How often to update the wind quantities
   WIND_0_moving_star  0   # 1=star moves on grid, 0=static
   WIND_0_acceleration 0   # 0=inject wind at v_inf, 1=accelerate with beta law


Special-purpose boundaries
----------------------------------------------------------------

Boundaries for Jet/Disk simulations: “equator-reflect” and “jet”
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The “jet” internal boundary condition sets a strong supersonic inflow in
the boundary region near the origin. It is an internal boundary
condition because it only operates on a small part of one boundary. The
opening angle of the jet is zero, and its width (in grid cells) is
specified by the parameter “JETradius” in the paramter file. The jet
properties are also in the paramter file, e.g.,

::

   JETradius 4
   JETdensity 1.0
   JETpressure 1.0
   JETvelocity 6.45
   JETambRO 1.0
   JETambPG 0.001
   JETambVX 0.0
   JETambVY 0.0
   JETambVZ 0.0
   JETambBX 1.0
   JETambBY 0.0
   JETambBZ 0.0

The “JETambXX” parameters set the state of the uniform external medium.

Generally only one side of a jet is simulated, because the system is
assumed to have reflection symmetry in the equatorial plane. This is not
a simple reflecting boundary however, because we assume that the system
has a poloidal magnetic field and so the normal component of the field
is continuous across the equator whereas the tangential component is
assumed to be reversed. This is what the “equator-reflect” boundary
does.

This has not been tested in 3D (where the radial component of the field
in the equatorial plane should be reversed, but the rotational component
should not be if there is a toroidal component), but in 2D axisymmetry
it works well. Probably in 3D you should model the whole system if you
are interested in the disk at all, and for that these boundary
conditions are not going to be useful anyway.

Double Mach Reflection test: “DMR” and “DMR2”
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

These are for the double Mach reflection test problem (Woodward & Colella
1984), set up with ``ics DMR`` (see :ref:`parameter-file`). DMR is the
upper boundary where the shock is inflowing: cells ahead of the moving
shock get the pre-shock state, and cells behind it the post-shock state.
DMR2 is the lower boundary at x<1/6, where we ignore the reflecting
boundary condition and just enforce the post-shock state at the grid
cells adjacent to the boundary.

These boundary conditions have no parameters: the test problem is
hard-coded. The shock has Mach number 10 and an angle of 60 degrees to
the x-axis, and starts at x=1/6 on the lower boundary; the pre-shock
state is :math:`\rho=1.4`, :math:`p=1`, :math:`v=0`, and the post-shock
state is :math:`\rho=8`, :math:`p=116.5`,
:math:`(v_x,v_y)=(7.1447,-4.125)`, with :math:`\gamma=1.4`. They only
work with the Euler equations, in 2D.

StarBench test problems: “SB1”
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

This is not used for any published test problem; a test was proposed but
not ever developed to the point where it was considered a good test of
any specific property of a solver.

Radiative Shock Tests: “RadShock” and “RadShock2”
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

These boundary conditions are for 1D and 2D simulations of radiative
shocks, where the aim is to set up a steady (or overstable) shock wave
with a post-shock cooling region. The downstream boundary is either
reflecting or absorbing. It can have a sink term that removes mass from
the grid and/or enforce a specific mass flux through the downstream
boundary. All of these conditions have some issues because the flow is
inherently non-steady if the shock is overstable, and so it is probably
best to just use a simple reflecting boundary condition in this case.
For stable shocks the condition that tries to enforce a given mass flux
through the boundary is probably good.
