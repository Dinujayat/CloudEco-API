import pandas as pd
import matplotlib.pyplot as plt

# -------------------------------
# CONFIG: Add your CSV files here
# -------------------------------
files = {
    "1 Pod": "summary_pods_1.csv",
    "2 Pods": "summary_pods_2.csv",
    "4 Pods": "summary_pods_4.csv",
    "6 Pods": "summary_pods_6.csv"
}

# -------------------------------
# Load all data
# -------------------------------
data = {}

for label, file in files.items():
    df = pd.read_csv(file)
    data[label] = df

# -------------------------------
# Plot 1: Users vs Latency
# -------------------------------
plt.figure(figsize=(10, 6))

for label, df in data.items():
    plt.plot(df["users"], df["avg_response_time_ms"], marker='o', label=label)

plt.xlabel("Concurrent Users")
plt.ylabel("Average Response Time (ms)")
plt.title("Users vs Latency Across Pod Configurations")
plt.legend()
plt.grid()

plt.savefig("users_vs_latency.png")
plt.show()

# -------------------------------
# Plot 2: Pods vs Threshold Latency
# -------------------------------

pods = []
latencies = []

for label, df in data.items():
    # Find threshold (latency spike)
    threshold_latency = df["avg_response_time_ms"].iloc[0]

    for i in range(1, len(df)):
        if df["avg_response_time_ms"].iloc[i] > 1.5 * df["avg_response_time_ms"].iloc[i-1]:
            threshold_latency = df["avg_response_time_ms"].iloc[i-1]
            break

    pods.append(int(label.split()[0]))
    latencies.append(threshold_latency)

plt.figure(figsize=(8, 5))
plt.bar(pods, latencies)

plt.xlabel("Number of Pods")
plt.ylabel("Avg Response Time at Threshold (ms)")
plt.title("Pods vs Threshold Latency")

plt.savefig("pods_vs_threshold.png")
plt.show()