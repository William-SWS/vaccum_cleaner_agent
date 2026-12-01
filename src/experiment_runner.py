import argparse
import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from environment import Configuration, Environment
from metrics import run_episode
from simple_reflex_agent import SimpleReflexAgent
from model_based_agent import ModelBasedAgent

AGENT_FACTORIES = {
    "simple_reflex": SimpleReflexAgent,
    "model_based": ModelBasedAgent,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compara os agentes em um lote de configuracoes aleatorias.")
    parser.add_argument("--grid-size", type=int, default=10)
    parser.add_argument("--episodes", type=int, default=100)
    parser.add_argument("--max-steps", type=int, default=500)
    parser.add_argument("--dirt-probability", type=float, default=0.3)
    parser.add_argument("--obstacle-probability", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    return parser.parse_args()


def run_batch(config, episodes: int, max_steps: int, seed: int) -> dict[str, dict[str, list[int]]]:
    rng = random.Random(seed)
    episode_seeds = [rng.randrange(2**32) for _ in range(episodes)]

    results = {name: {"metric_a": [], "metric_b": []} for name in AGENT_FACTORIES}
    for episode_seed in episode_seeds:
        for name, agent_class in AGENT_FACTORIES.items():
            env = Environment(config, seed=episode_seed)
            agent = agent_class()
            result = run_episode(agent, env, max_steps=max_steps)
            results[name]["metric_a"].append(result.metric_a)
            results[name]["metric_b"].append(result.metric_b)
    return results


def save_results_csv(results: dict, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for metric in ("metric_a", "metric_b"):
        scores_by_agent = {name: values[metric] for name, values in results.items()}
        pd.DataFrame(scores_by_agent).to_csv(output_dir / f"scores_{metric}.csv", index=False)


def save_run_metadata(args: argparse.Namespace, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    metadata = {key: (str(value) if isinstance(value, Path) else value) for key, value in vars(args).items()}
    with open(output_dir / "run_metadata.json", "w") as metadata_file:
        json.dump(metadata, metadata_file, indent=2)


def print_summary(results: dict) -> None:
    for name, values in results.items():
        for metric in ("metric_a", "metric_b"):
            scores = np.array(values[metric])
            print(f"{name} - {metric}: media={scores.mean():.2f} desvio={scores.std():.2f}")


def plot_results(results: dict, output_dir: Path) -> None:
    agent_names = list(results.keys())
    for metric in ("metric_a", "metric_b"):
        scores_by_agent = [results[name][metric] for name in agent_names]
        means = [np.mean(scores) for scores in scores_by_agent]
        stds = [np.std(scores) for scores in scores_by_agent]

        plt.figure(figsize=(8, 5))
        plt.bar(agent_names, means, yerr=stds, capsize=10)
        plt.ylabel("Pontuacao media")
        plt.title(f"Metrica {metric}")
        plt.savefig(output_dir / f"barplot_{metric}.png")
        plt.close()

        plt.figure(figsize=(8, 5))
        plt.boxplot(scores_by_agent, tick_labels=agent_names)
        plt.ylabel("Pontuacao")
        plt.title(f"Distribuicao das pontuacoes - Metrica {metric}")
        plt.savefig(output_dir / f"boxplot_{metric}.png")
        plt.close()


def main() -> None:
    args = parse_args()
    config = Configuration(
        width=args.grid_size,
        height=args.grid_size,
        dirt_probability=args.dirt_probability,
        obstacle_probability=args.obstacle_probability,
    )

    results = run_batch(config, args.episodes, args.max_steps, args.seed)

    print_summary(results)
    save_results_csv(results, args.output_dir)
    save_run_metadata(args, args.output_dir)
    plot_results(results, args.output_dir)


if __name__ == "__main__":
    main()