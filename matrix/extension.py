import sysconfig
import subprocess
import sys
from pathlib import Path

subprocess.run([sys.executable, '-m', 'cython', '-3', '../../matrix/worker.pyx','-o','typed.c'],check=True)
subprocess.run(['gcc','-O3','-fPIC','-shared','-I'+sysconfig.get_path('include'),'typed.c','-o',
                'worker'+sysconfig.get_config_var('EXT_SUFFIX')],check=True)
