.. _parallel:

Running in parallel
===================

PION runs in parallel with MPI and OpenMP together:

+ **MPI**: the simulation domain is split into sub-domains, one for each MPI process.  Each process updates its own sub-domain, and exchanges boundary data (ghost cells) with its neighbours.
+ **OpenMP**: each MPI process uses several threads to loop over the cells of its sub-domain (hydrodynamics, microphysics and ray-tracing).

Parallel runs need executables compiled with ``-DPION_PARALLEL=ON`` (MPI) and ``-DPION_OMP=ON`` (OpenMP); see :ref:`compilation`.
Silo is the recommended file format for parallel runs, so PION should also be compiled with Silo (``-DPION_USE_SILO=ON``).


Number of MPI processes
-----------------------

**The number of MPI processes must be a power of 2** (1, 2, 4, 8, 16, ...).

PION chooses the decomposition itself: starting from the whole domain, it repeatedly halves the sub-domains along the axis where they are longest.
For example, a 2D domain twice as long in X as in Y, run on 8 processes, is split into 4 sub-domains along X and 2 along Y.
All levels of a nested grid use the same decomposition as level 0 (each level is split into the same number of sub-domains along each axis).

Small sub-domains spend relatively more time exchanging ghost cells, and the overhead of OpenMP threads is larger for small sub-domains, so do not use more processes and threads than the problem size justifies.
Short test runs with different numbers of processes and threads are the best way to choose.

A simulation can be restarted from a snapshot with a different number of MPI processes (still a power of 2), e.g. to move to a larger allocation.


Nested grids
^^^^^^^^^^^^

On nested grids (see :ref:`nested-grid`), each sub-domain of a refined level must lie inside the sub-domain of a single process on the next coarser level.
PION checks this at startup, and stops with an error message if it is not true.  Two conditions must be met along each axis that is split between processes:

+ The number of grid cells of each level, divided by the number of processes along the axis, must be a whole, **even** number.
+ The edge of each refined level must lie on a sub-domain boundary of the coarser level.  This is always true, because the refinement centre must be at the centre of the domain or on a domain boundary, and the decomposition always gives 1 or an even number of processes along each axis.

If a run stops with one of these errors, change the number of grid cells or the number of MPI processes.
Note that the number of processes along each axis comes from the shape of the domain, as described above.


OpenMP threads
--------------

The number of OpenMP threads per MPI process is set on the command line with ``omp-nthreads=N`` (see :ref:`command-line`).
**Without this option PION uses one thread**, whatever ``OMP_NUM_THREADS`` is set to.
``N`` is reduced, with a warning, if it is larger than the number of cores that the process may use (set by the binding options of ``mpirun`` or ``srun``), or than ``OMP_THREAD_LIMIT`` if that is set.
Older versions of PION instead reduced ``N`` to ``OMP_NUM_THREADS`` without a warning, and did not check ``OMP_THREAD_LIMIT``.

.. note::

  The environment variable ``OMP_THREAD_LIMIT`` is a hard upper limit on the number of OpenMP threads of a program, which the program cannot change.
  Some HPC systems set it, e.g. to 1 in an interactive job that did not ask for several CPUs per task.
  If it is set, unset it or set it to at least ``N`` before running PION.

Each thread has its own copy of the microphysics solver (including NEMO), so the microphysics of different cells is calculated independently by the threads.

Since version 3.0.0-dev.5 the ray-tracer also uses the threads, for point sources in 2D and 3D and for sources at infinity.
Each cell needs the optical depths of the cells between it and the source, so the threads trace the grid in columns, outwards from the source, and a thread waits for the neighbouring columns nearer the source when it gets ahead of them.
The results do not depend on the number of threads.
In a 128³ test (one point source, MPv3, one MPI process) the ray-tracing took 5.8 s with 1 thread, 1.8 s with 4 and 1.2 s with 16 threads; before, it took about a quarter of the run time with 16 threads.
The time spent in the ray-tracer is printed at the end of each run (the line ``TOTALS RT:``, with its share of the run time and, for MPI, the time spent exchanging the column densities between processes).
With MPI, the sub-domains along each ray are traced one after another (each process waits for the column densities from the processes nearer the source), so the ray-tracing does not get faster with more processes in the same way as the rest of the code.
Since version 3.0.0-dev.6, a process that waits for the column densities of one source traces the other sources whose column densities have already arrived, so with several sources the processes wait less.
In a 128³ test with two sources in opposite corners of the domain (8 or 16 MPI processes), the run was 10–18% faster; with one source nothing changes.


Choosing processes and threads
------------------------------

Some guidelines for HPC systems:

+ Use (MPI processes per node) × (threads per process) = (cores per node).
+ Keep the threads of each process on one socket (CPU) of the node, so that they share the same memory.  For example, on nodes with 2 sockets of 20 cores, use 4 processes per node with 10 threads each (2 processes per socket), or 2 processes per node with 20 threads each.
+ Bind processes and threads to cores (``srun --cpu-bind=cores``, ``OMP_PLACES=cores``, ``OMP_PROC_BIND=close``), so that the operating system does not move them between cores.
+ Remember that the total number of MPI processes must be a power of 2.

On a workstation or laptop, start a parallel run with ``mpirun`` (or ``mpiexec``), for example with 4 processes of 2 threads each:

.. code-block:: bash

  $ mpirun -np 4 ./icgen-ng params.txt omp-nthreads=2
  $ mpirun -np 4 ./pion-ng MyRun_0000.00000000.silo omp-nthreads=2

With binding, give each process as many cores as it has threads.
With Open MPI, ``--map-by slot:PE=N --bind-to core`` binds each process to ``N`` cores; ``--bind-to core`` on its own binds each process to a single core, so that all of its threads share one core.
``--report-bindings`` prints the cores of each process:

.. code-block:: bash

  $ export OMP_PLACES=cores OMP_PROC_BIND=close
  $ mpirun -np 4 --map-by slot:PE=10 --bind-to core --report-bindings \
      -x OMP_PLACES -x OMP_PROC_BIND \
      ./pion-ng MyRun_0000.00000000.silo omp-nthreads=10


Batch jobs (Slurm)
------------------

Most HPC systems use the `Slurm <https://slurm.schedmd.com/>`_ batch system.
The PION repository has an example job script, ``scripts/slurm-example.sh``, which runs ``icgen-ng`` and then ``pion-ng`` on 4 nodes with 4 MPI processes per node and 10 OpenMP threads per process.
To use it, change the partition, account, modules and paths to those of your system, and then submit it with ``sbatch slurm-example.sh``.

The important parts of the script are:

.. code-block:: bash

  #SBATCH --nodes=4
  #SBATCH --ntasks=16             # MPI processes: a power of 2
  #SBATCH --ntasks-per-node=4
  #SBATCH --ntasks-per-socket=2
  #SBATCH --cpus-per-task=10      # OpenMP threads per process
  #SBATCH --exclusive
  #SBATCH --mem=0

  export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK}
  export OMP_PLACES=cores
  export OMP_PROC_BIND=close
  # srun does not inherit --cpus-per-task from sbatch in recent Slurm versions
  export SRUN_CPUS_PER_TASK=${SLURM_CPUS_PER_TASK}

  srun --cpu-bind=cores ${PION_DIR}/pion-ng ${IC_FILE} \
    omp-nthreads=${OMP_NUM_THREADS} \
    outfile=${OUTDIR}/${RUN_NAME} \
    redirect=${OUTDIR}/log_${RUN_NAME} \
    maxwalltime=5.75

Set ``maxwalltime`` (in hours) a little below the time limit of the job, so that PION writes a final snapshot and stops cleanly before the job is killed.
To continue the run in a new job, restart from the last snapshot (see :ref:`command-line-restart`).


Log files and output
--------------------

+ With ``redirect=PATH`` each MPI process writes its log to ``PATH_<rank>.log``.  In ``Release`` builds only rank 0 writes log messages, unless PION was compiled with ``-DLOG_ALL_PROCS=ON``.  See :ref:`command-line-logs`.
+ Parallel Silo snapshots are written by all processes together into a small number of files for each snapshot, with all levels of a nested grid (one file per about 3×10\ :sup:`7` cells, but at most one per process; ``silo_numfiles=N`` sets the number).  PyPion and VisIt read these directly (see :ref:`python_usage`), and a snapshot can be read by any number of processes, so a simulation can be restarted on a different number of processes.
