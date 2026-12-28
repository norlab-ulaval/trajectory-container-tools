### Runtime Validation of Joblib CPU Usage

There are several effective ways to validate how many CPUs Joblib is actually using during runtime. Here are the most reliable methods:

#### Method 1: Using Joblib's Built-in Verbose Output

The simplest way is to use Joblib's `verbose` parameter, which provides detailed information about parallel execution:

```python
from joblib import Parallel, delayed

# Enable verbose output to see actual worker count
results = Parallel(n_jobs=-1, backend='loky', verbose=10)(
    delayed(your_function)(item) for item in items
)
```

**Verbose levels:**
- `verbose=1`: Basic information
- `verbose=10`: Detailed information including worker count
- `verbose=50`: Maximum verbosity

**Sample output:**
```
[Parallel(n_jobs=8)]: Using backend LokyBackend with 8 concurrent workers.
[Parallel(n_jobs=8)]: Done   1 tasks      | elapsed:    0.1s
[Parallel(n_jobs=8)]: Done   8 tasks      | elapsed:    0.2s
```

#### Method 2: Programmatic CPU Count Validation

Create a validation function that checks the actual number of workers:

```python
import psutil
import multiprocessing as mp
from joblib import Parallel, delayed
import time
import os

def validate_joblib_cpu_usage(n_jobs=-1, backend='loky'):
    """
    Validate and return the actual number of CPUs Joblib will use.
    """
    # Get system information
    system_cpu_count = mp.cpu_count()
    available_cpu_count = len(psutil.Process().cpu_affinity()) if hasattr(psutil.Process(), 'cpu_affinity') else system_cpu_count
    
    # Determine expected worker count based on n_jobs parameter
    if n_jobs == -1:
        expected_workers = system_cpu_count
    elif n_jobs < 0:
        expected_workers = system_cpu_count + 1 + n_jobs
    else:
        expected_workers = min(n_jobs, system_cpu_count)
    
    print(f"System CPU count: {system_cpu_count}")
    print(f"Available CPU count: {available_cpu_count}")
    print(f"Requested n_jobs: {n_jobs}")
    print(f"Expected workers: {expected_workers}")
    
    return expected_workers

def test_actual_parallelism():
    """Test function that reports which CPU core it's running on."""
    return os.getpid(), psutil.Process().cpu_num() if hasattr(psutil.Process(), 'cpu_num') else 'N/A'

def validate_runtime_cpu_usage(items, n_jobs=-1, backend='loky'):
    """
    Run a test to validate actual CPU usage during execution.
    """
    print("=== Joblib CPU Usage Validation ===")
    
    # Pre-execution validation
    expected_workers = validate_joblib_cpu_usage(n_jobs, backend)
    
    # Run test with actual parallel execution
    print(f"\nRunning test with {len(items)} items...")
    start_time = time.time()
    
    results = Parallel(n_jobs=n_jobs, backend=backend, verbose=10)(
        delayed(test_actual_parallelism)() for _ in items
    )
    
    end_time = time.time()
    
    # Analyze results
    unique_pids = set(pid for pid, _ in results)
    unique_cores = set(core for _, core in results if core != 'N/A')
    
    print(f"\n=== Results ===")
    print(f"Execution time: {end_time - start_time:.2f} seconds")
    print(f"Unique process IDs used: {len(unique_pids)}")
    print(f"Process IDs: {sorted(unique_pids)}")
    if unique_cores:
        print(f"CPU cores used: {sorted(unique_cores)}")
    
    return {
        'expected_workers': expected_workers,
        'actual_processes': len(unique_pids),
        'unique_pids': unique_pids,
        'unique_cores': unique_cores,
        'execution_time': end_time - start_time
    }

# Usage example
items = list(range(20))  # Test with 20 items
validation_results = validate_runtime_cpu_usage(items, n_jobs=-1, backend='loky')
```

#### Method 3: Integration with Your Existing Code

For your `post_process_shadown_data_container` function, add CPU validation:

```python
def post_process_shadown_data_container_with_validation(
        shadow_data_container: ShadowDataContainer,
        data_container_type,
        feature_name: Optional[str],
        enable_multiprocessing: bool = True,
        n_jobs=-1,
        chunk_size=1000,
        validate_cpu_usage=True) -> ShadowDataContainer:
    """
    Enhanced version with CPU usage validation.
    """
    
    if enable_multiprocessing and validate_cpu_usage:
        expected_workers = validate_joblib_cpu_usage(n_jobs, 'loky')
        print(f"[TCT] Multiprocessing enabled with {expected_workers} expected workers")
    
    # Your existing preprocessing code...
    del shadow_data_container['timestep_indexes']
    
    if not issubclass(data_container_type, NestedBaseTrajectory):
        shadow_data_container["feature_name"] = feature_name
    else:
        del shadow_data_container['feature_name']
    
    if issubclass(data_container_type, RosStampedFeature):
        shadow_data_container["timestamps"] = shadow_data_container["timestamps"]['data']
        validate_timestamp_integrity(data_container_type, feature_name, shadow_data_container)
        del shadow_data_container['type']
    
    # Process items with CPU usage monitoring
    items_to_process = list(shadow_data_container.items())
    
    if enable_multiprocessing and len(items_to_process) > 1:
        from joblib import Parallel, delayed
        
        # Monitor CPU usage during processing
        if validate_cpu_usage:
            print(f"[TCT] Processing {len(items_to_process)} items with multiprocessing...")
            
        results = Parallel(n_jobs=n_jobs, backend='loky', verbose=1 if validate_cpu_usage else 0)(
            delayed(process_single_item)(item, data_container_type, feature_name) 
            for item in items_to_process
        )
        
        # Update container with results
        for key, processed_value in results:
            shadow_data_container[key] = processed_value
    else:
        # Sequential processing
        print(f"[TCT] Processing {len(items_to_process)} items sequentially...")
        for item in items_to_process:
            key, processed_value = process_single_item(item, data_container_type, feature_name)
            shadow_data_container[key] = processed_value
    
    return shadow_data_container
```

#### Method 4: Real-time CPU Monitoring During Execution

Create a monitoring utility that tracks CPU usage in real-time:

```python
import threading
import psutil
import time
from collections import defaultdict

class CPUUsageMonitor:
    def __init__(self, interval=0.1):
        self.interval = interval
        self.monitoring = False
        self.cpu_usage_history = []
        self.process_count_history = []
        self.monitor_thread = None
    
    def start_monitoring(self):
        """Start monitoring CPU usage in a separate thread."""
        self.monitoring = True
        self.cpu_usage_history = []
        self.process_count_history = []
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop monitoring and return statistics."""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
        
        if self.cpu_usage_history:
            avg_cpu = sum(self.cpu_usage_history) / len(self.cpu_usage_history)
            max_cpu = max(self.cpu_usage_history)
            avg_processes = sum(self.process_count_history) / len(self.process_count_history)
            max_processes = max(self.process_count_history)
            
            return {
                'average_cpu_usage': avg_cpu,
                'peak_cpu_usage': max_cpu,
                'average_process_count': avg_processes,
                'peak_process_count': max_processes,
                'samples': len(self.cpu_usage_history)
            }
        return None
    
    def _monitor_loop(self):
        """Internal monitoring loop."""
        while self.monitoring:
            cpu_percent = psutil.cpu_percent()
            python_processes = len([p for p in psutil.process_iter(['name']) 
                                  if p.info['name'] and 'python' in p.info['name'].lower()])
            
            self.cpu_usage_history.append(cpu_percent)
            self.process_count_history.append(python_processes)
            time.sleep(self.interval)

# Usage with your processing function
def process_with_cpu_monitoring(shadow_data_container, data_container_type, feature_name, n_jobs=-1):
    """Process data while monitoring CPU usage."""
    
    monitor = CPUUsageMonitor(interval=0.1)
    
    print("Starting CPU monitoring...")
    monitor.start_monitoring()
    
    try:
        # Your actual processing
        result = post_process_shadown_data_container_with_validation(
            shadow_data_container, data_container_type, feature_name, 
            enable_multiprocessing=True, n_jobs=n_jobs, validate_cpu_usage=True
        )
        
    finally:
        stats = monitor.stop_monitoring()
        
        if stats:
            print("\n=== CPU Usage Statistics ===")
            print(f"Average CPU usage: {stats['average_cpu_usage']:.1f}%")
            print(f"Peak CPU usage: {stats['peak_cpu_usage']:.1f}%")
            print(f"Average Python processes: {stats['average_process_count']:.1f}")
            print(f"Peak Python processes: {stats['peak_process_count']}")
            print(f"Monitoring samples: {stats['samples']}")
    
    return result
```

#### Method 5: Jupyter Notebook Specific Monitoring

For Jupyter notebooks, create a cell magic for easy CPU monitoring:

```python
from IPython.core.magic import line_magic, cell_magic, magics_class, Magics
from IPython import get_ipython

@magics_class
class JoblibMonitor(Magics):
    
    @cell_magic
    def monitor_joblib(self, line, cell):
        """Cell magic to monitor Joblib CPU usage."""
        import psutil
        import time
        
        # Get initial state
        initial_processes = set(p.pid for p in psutil.process_iter())
        start_time = time.time()
        
        print("=== Starting Joblib monitoring ===")
        
        # Execute the cell content
        result = self.shell.run_cell(cell)
        
        end_time = time.time()
        
        # Get final state
        final_processes = set(p.pid for p in psutil.process_iter())
        new_processes = final_processes - initial_processes
        
        print(f"=== Joblib monitoring complete ===")
        print(f"Execution time: {end_time - start_time:.2f} seconds")
        print(f"New processes created: {len(new_processes)}")
        
        return result

# Register the magic
get_ipython().register_magic_function(JoblibMonitor)

# Usage in Jupyter notebook:
# %%monitor_joblib
# your_joblib_code_here()
```

#### Best Practices for CPU Validation

#### 1. **Environment-Specific Considerations:**
```python
def get_environment_info():
    """Get comprehensive environment information."""
    import platform
    import os
    
    info = {
        'platform': platform.platform(),
        'python_version': platform.python_version(),
        'cpu_count_mp': mp.cpu_count(),
        'cpu_count_os': os.cpu_count(),
        'available_memory_gb': psutil.virtual_memory().total / 1e9,
        'is_jupyter': 'ipykernel' in sys.modules,
        'is_docker': os.path.exists('/.dockerenv')
    }
    
    return info

# Print environment info before processing
env_info = get_environment_info()
for key, value in env_info.items():
    print(f"{key}: {value}")
```

#### 2. **Performance Logging:**
```python
import logging

# Configure logging for CPU usage tracking
logging.basicConfig(level=logging.INFO, 
                   format='%(asctime)s - %(levelname)s - %(message)s')

def log_cpu_usage(func):
    """Decorator to log CPU usage for any function."""
    def wrapper(*args, **kwargs):
        expected_workers = validate_joblib_cpu_usage(kwargs.get('n_jobs', -1), 'loky')
        logging.info(f"Starting execution with {expected_workers} expected workers")
        
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        logging.info(f"Execution completed in {end_time - start_time:.2f} seconds")
        return result
    return wrapper

# Usage
@log_cpu_usage
def your_processing_function(data, n_jobs=-1):
    # Your Joblib processing code here
    pass
```

These methods will give you comprehensive runtime validation of Joblib's CPU usage, helping you optimize performance and debug any multiprocessing issues in your trajectory container tools.
