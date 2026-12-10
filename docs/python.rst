.. _python_usage:

Using Python to plot simulation
=========================================

`PyPion <https://github.com/greensh16/PyPion>`_ (``pypion`` on `PyPI <https://pypi.org/project/pypion/>`_) is a Python library by Sam Green, Jonathan Mackey and Arun Mathew that reads Silo data files from PION simulations and plots the data.
It reads the snapshot files of PION 3.0.0-dev.2 and later, which have all levels of a nested grid in one set of files, and also the snapshots of earlier versions of PION, which have one set of files per level.
It works for 1D, 2D, and 3D data files and for any number of nested-grid levels, with Python 3.9 or later.
Its own documentation is at https://www.sgreen.au/PyPion/.

`Silo <https://github.com/LLNL/Silo>`_ is both a scientific database format and a data I/O library, producing machine-independent data files that can be easily shared between different computing architectures.
PyPion reads PION snapshots into numpy arrays and plots them, with one of two readers ("backends"):

+ ``backend="rusilo"``: a reader written in Rust (`Rusilo <https://github.com/greensh16/rusilo>`_), which is included in PyPion and needs nothing else.  It reads Silo files written with the PDB driver, which is what PION writes.
+ ``backend="silo"`` (the default): the python module of the Silo library (``Silo``), which is not on PyPI and has to be compiled.  It also reads Silo files written with HDF5, and it is needed for the ``yt`` interface (``pion2yt``) and the chemistry functions of PyPion.


.. _install_python:

Installing PyPion
----------------------------------

Create a Python `virtual environment <https://docs.python.org/3/library/venv.html>`_ and install PyPion in it (recent Linux distributions and Homebrew do not allow ``pip install`` into the system Python):

.. code-block:: bash

  $ python3 -m venv ~/pion-venv
  $ source ~/pion-venv/bin/activate
  $ python -m pip install --upgrade pip
  $ python -m pip install pypion matplotlib

This is all you need to read PION snapshots with ``backend="rusilo"``.
This command should run without errors:

.. code-block:: bash

  $ python -c "from pypion.ReadData import ReadData; from pypion.rusilo import SiloFile"

Activate the virtual environment (``source ~/pion-venv/bin/activate``) every time you open a new terminal to use PyPion.
PyPI has PyPion wheels, with the Rust reader compiled, for Linux (x86_64 and aarch64), macOS and Windows; on other platforms ``pip`` compiles it, which needs a Rust compiler.
For ``yt``, install ``pypion[yt]`` instead of ``pypion``.

.. versionchanged:: 3.0.0-dev.2
   PyPion 2.0 and later read snapshots with all levels in one set of files as well as older ones; PyPion 1.1 and earlier cannot read the new snapshots.
   Versions 2.0.0 and 2.0.1 were published as ``pion-reader``, with the module renamed to ``pion_reader``.
   Since version 2.1.0 the package and the module are ``pypion`` again, and PyPion 2.3.0 added the Rust reader.
   If you installed pion-reader, replace it with pypion (``python -m pip uninstall pion-reader``, then install ``pypion``), and change ``pion_reader`` to ``pypion`` in the imports of your scripts (e.g. ``from pypion.ReadData import ReadData``).
   The last version of pion-reader, 2.0.2, only installs pypion, with a module ``pion_reader`` that still works but prints a deprecation warning.

The Silo python module (default backend)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

To use the default backend, compile Silo and its python module for the same virtual environment:

1. With the virtual environment active, compile Silo and its python module with the script ``extra_libraries/install_silo.sh`` from the PION source code (see :ref:`getting-pion`).  The script builds the python module only if it finds the Python development headers (``Python.h``), and it builds it for the ``python3`` that is first in your ``PATH``, i.e. the one in the virtual environment.
2. Tell the virtual environment where to find the Silo python module.

The python module must be compiled for the same Python version as the virtual environment.
If you upgrade Python, or create the virtual environment with a different Python, then compile Silo again.

Debian and Ubuntu
""""""""""""""""""""""""""""""""""""""""""

.. code-block:: bash

  $ sudo apt install build-essential cmake wget python3-dev python3-venv
  $ source ~/pion-venv/bin/activate
  $ mkdir -p ~/.cache/silo-build && cd ~/.cache/silo-build
  $ SILO_PREFIX=$HOME/.local/silo bash ~/pion/extra_libraries/install_silo.sh
  $ python -c 'import pathlib, site; p = pathlib.Path(site.getsitepackages()[0]) / "silo_local.pth"; p.write_text(str(pathlib.Path.home() / ".local/silo/lib") + "\n"); print(p)'

Change ``~/pion`` to the location of your copy of the PION source code.
The script downloads and compiles Silo in the current directory (here ``~/.cache/silo-build``, which you can delete afterwards), and installs it in ``~/.local/silo``.
Check that the output of the script contains the line ``*** Silo python module: ON``; if it says ``OFF`` then the Python development headers were not found.

The last command writes a file ``silo_local.pth`` into the virtual environment, so that Python finds ``Silo.so`` in ``~/.local/silo/lib`` without changing ``sys.path`` or ``PYTHONPATH``.
If Python later cannot load ``libsilo.so``, add ``export LD_LIBRARY_PATH="$HOME/.local/silo/lib:$LD_LIBRARY_PATH"`` to your shell startup file.

Debian 12/13 and recent Ubuntu versions also have a system package ``python3-silo``.
It works only with the system Python (or a virtual environment created with ``--system-site-packages``), and it has not been tested with PyPion; older versions of the package (Silo 4.10) do not work.

macOS
""""""""""""""""""""""""""""""""""""""""""

Install Apple's command-line tools and `Homebrew <https://brew.sh/>`_ as described in :ref:`compile-macos`, create the virtual environment with Homebrew's ``python3`` (``brew install python3 cmake wget``), and then:

.. code-block:: bash

  $ source ~/pion-venv/bin/activate
  $ mkdir -p ~/.cache/silo-build && cd ~/.cache/silo-build
  $ bash ~/pion/extra_libraries/install_silo.sh
  $ python -c 'import pathlib, site; p = pathlib.Path(site.getsitepackages()[0]) / "silo_local.pth"; p.write_text(str(pathlib.Path.home() / ".local/silo/lib") + "\n"); print(p)'

On macOS the script installs Silo in ``~/.local/silo``, which is the same library that PION uses (see :ref:`compile-macos`), so you only need one copy.
If you already compiled Silo for PION with the Homebrew ``python3``, and ``~/.local/silo/lib/Silo.so`` exists, then you can skip the ``install_silo.sh`` step.

On Apple Silicon Macs, make sure that Homebrew, Python and the terminal are all native (``arm64``), not running under Rosetta: ``uname -m`` and ``python3 -c "import platform; print(platform.machine())"`` should both print ``arm64``.

Check the installation
""""""""""""""""""""""""""""""""""""""""""

With the virtual environment active, this should print the location of ``Silo.so`` without errors:

.. code-block:: bash

  $ python -c "import Silo; from pypion.ReadData import ReadData; print(Silo.__file__)"


.. _use_python:

Using PyPion to look at simulation data
-----------------------------------------------

The main scripts in the library are:

+ :code:`SiloHeader_data.py` - Which opens the silo file and reads all of the important header variables (eg. sim_time, xmax, xmin, etc.).
+ :code:`ReadData.py` - Opens the directory in the silo (or vtk, or fits) file and reads the requested variable data (eg. density, temp, etc.).
+ :code:`Plotting_Classes.py` - Sets up a plotting function and the figure.

For the following example of how to plot PION data we are using the data created from the simulation in :ref:`example-sim`.
Make sure you run python3 from the directory containing the data files (or include the path in the filename strings).
You can also download the python script for the following example here: :download:`plot_pypion_ex.py <build_scripts/plot_pypion_ex.py>`.
Make sure to edit the ``data_path`` variable appropriately before trying to run this script.

1. Import modules:

  First we import some modules liks numpy and astropy to help with the data analysis:

    .. code-block:: python 
      
      import numpy as np
      from astropy import units as u
      import matplotlib.pyplot as plt

  
  We import the PyPion library, here using ``ReadData`` module which inherits from the ``SiloHeader_data`` module.  One could also import the ``Plotting_Classes`` module for some higher level functions.

    .. code-block:: python

      from pypion.ReadData import ReadData


2. Bring in the data:

  We're going to plot all the levels of one snapshot here.
  A snapshot is one file with all levels, ``<OutputFile>_0000.<step>.silo`` (large simulations split it into several files, ``_0001`` etc.; give the ``_0000`` file and PyPion finds the others).
  Then choose to read the variable ``Density`` from the snapshot.
  Again you'll need to change the ``data_path``.

    .. code-block:: python 

      data_path='/Users/jm/Documents/CODE/pion-dev/test/problems/Wind2D/'
      snapshot = data_path+'Wind2D_HD_l3n0128_0000.00009216.silo'

      read_data = ReadData(snapshot, backend="rusilo")
      param = 'Density'
      data = read_data.get_2Darray(param)
      density = data['data']
      lim_max = data['max_extents'] * u.cm
      lim_min = data['min_extents'] * u.cm
      sim_time = (data['sim_time']*u.s).to(u.Myr)

  ``backend="rusilo"`` reads the snapshot with the Rust reader included in PyPion; leave it out to use the Silo python module (see :ref:`install_python`).
  ``data['data']`` is a list with one array for each level.
  Snapshots of nested grids written by PION before version 3.0.0-dev.2 have one file per level; for these, pass a list of the files of all levels instead, e.g. ``ReadData([data_path+'Wind2D_HD_l3n0128_level00_0000.00009216.silo', ..._level01_..., ..._level02_...])``.

3. Plot the data (here on a log scale, using imshow):

  Now that we have all the data we need, we can start to plot it. First let's create an empty figure instance.
  To plot the data from all the levels onto the same figure we need to loop over each level's data to plot it to the figure.

    .. code-block:: python

      fig = plt.figure()
      for i in range(len(density)):
        log_data = np.log10(density[i])
        plt.xlim(lim_min[0][0].value, lim_max[0][0].value)
        plt.ylim(lim_min[0][1].value, lim_max[0][1].value)
        im1 = plt.imshow(log_data, interpolation='nearest', cmap="viridis",
            extent=[lim_min[i][0].value, lim_max[i][0].value,
            lim_min[i][1].value, lim_max[i][1].value],
            origin='lower', vmax=-22, vmin=-27)

      plt.title('Time = %5.5f Myr' % sim_time.value)
      plt.show()


These are the basics you'll need to plot the simulation data; if you need to do other things like adding a colorbar or reflecting the data about the x-axis then see the Plotting_Classes.py script in the `PyPion repository <https://github.com/greensh16/PyPion>`_ and the `PyPion documentation <https://www.sgreen.au/PyPion/plotting.html>`_.
Here is an example script that makes the same plot as above, but now using the Plotting_Classes.py routines: :download:`plot_pypion2.py <build_scripts/plot_pypion2.py>`.


.. _issues_python:

Known issues with Python
------------------------------

There are a couple known issues with the python library.

+ If you run PyPion over ssh without an X server, or in a batch job, use a non-interactive matplotlib backend and save figures with ``plt.savefig()`` instead of ``plt.show()``.  Set the backend before importing ``matplotlib.pyplot``:

  .. code-block:: python

      import matplotlib
      matplotlib.use('Agg')
      import matplotlib.pyplot as plt

+ To stop python from printing matplotlib deprecation warnings to the screen, add the following after importing matplotlib:

  .. code-block:: python

      import warnings
      warnings.filterwarnings("ignore", category=matplotlib.MatplotlibDeprecationWarning)

+ ``ImportError: No module named Silo`` or ``ModuleNotFoundError: No module named 'Silo'`` (with the default backend) means that Python cannot find ``Silo.so``: use ``backend="rusilo"``, or check that the virtual environment is active and that ``silo_local.pth`` points to the directory containing ``Silo.so`` (see :ref:`install_python`).  An error about an undefined symbol or a wrong architecture means that ``Silo.so`` was compiled for a different Python version or architecture, and needs to be compiled again.
