import tracemalloc

# Function causing a memory leak by holding references
def leaky_function():
    data = []
    for i in range(1000):
        data.append("Leaky string" * 100)

# Start tracing memory allocations
tracemalloc.start()

# Call the function multiple times
for _ in range(100):
    leaky_function()

# Get current memory usage statistics
snapshot = tracemalloc.take_snapshot()
top_stats = snapshot.statistics('lineno')

# Display the top memory-consuming lines
print("[ Top 10 Memory-consuming Lines ]")
for stat in top_stats[:10]:
    print(stat)
