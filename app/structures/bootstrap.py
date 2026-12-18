import numpy as np


def bootstrap(values, repeats=1000, statistic=np.mean, seed=42):
    rng = np.random.default_rng(seed)
    n = len(values)
    results = []

    for _ in range(repeats):
        
        sample = rng.choice(values, size=n, replace=True)
        results.append(statistic(sample))

    return np.array(results)

def analyze_bootstrap(values: list[float], repeats: int = 1000) -> dict: 
    
    values_array = np.array(values, dtype=float)
    bootstrap_results = bootstrap(values_array, repeats=repeats, statistic=np.mean)

    orig_mean = round(float(np.mean(values_array)), 2)
    low = round(float(np.percentile(bootstrap_results, 2.5)), 2)
    high = round(float(np.percentile(bootstrap_results, 97.5)), 2)

    counts, bin_edges = np.histogram(bootstrap_results, bins=20)
    labels = [f"{bin_edges[i]:.2f}-{bin_edges[i+1]:.2f}" for i in range(len(counts))]
    # labels это подписи для графика

    return {
        "count": len(values_array), 
        "mean": orig_mean,
        "low": low,
        "high": high,
        "chart_data":{
            "labels": labels,
            "values": counts.tolist(),
        },
    }
    