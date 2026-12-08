import argparse
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt


def load_xvg(filename: str | Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Load time and radius of gyration components from a GROMACS .xvg file."""
    path = Path(filename)
    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")

    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if not stripped or stripped.startswith(("#", "@")):
                continue
            parts = stripped.split()
            if len(parts) == 5:
                rows.append([float(x) for x in parts])

    if not rows:
        raise ValueError(f"No valid 5-column data rows found in {path}")

    data = np.asarray(rows, dtype=float)
    return data[:, 0], data[:, 1], data[:, 2], data[:, 3], data[:, 4]


def compute_stats(values: np.ndarray) -> dict[str, float]:
    """Compute summary statistics for a 1D array of measurements."""
    return {
        "mean": float(np.mean(values)),
        "std": float(np.std(values)),
        "min": float(np.min(values)),
        "max": float(np.max(values)),
    }


def moving_average(values: np.ndarray, window: int) -> np.ndarray:
    """Compute a centered-style valid moving average over `window` frames."""
    if window <= 1 or window > len(values):
        return values
    kernel = np.ones(window, dtype=float) / window
    return np.convolve(values, kernel, mode="valid")


def plot_gyration(
    time: np.ndarray,
    rg: np.ndarray,
    rg_x: np.ndarray,
    rg_y: np.ndarray,
    rg_z: np.ndarray,
    output_path: str | Path,
    title: str = "Radius of Gyration",
    window: int = 0,
    show: bool = True,
) -> None:
    """Plot total and axial radius of gyration over time and save the figure."""
    plt.style.use("ggplot")

    font = {
        "family": "serif",
        "color": "darkred",
        "weight": "normal",
        "size": 14,
    }

    fig, ax = plt.subplots(figsize=(12, 8))

    ax.plot(time, rg, label="Rg", linewidth=1.5, alpha=0.85 if window > 1 else 1.0)
    if window > 1 and window <= len(rg):
        ma = moving_average(rg, window)
        offset = (window - 1) // 2
        ma_time = time[offset : offset + len(ma)]
        ax.plot(ma_time, ma, label=f"Rg ({window}-frame avg)", linewidth=2.2, color="black")

    ax.plot(time, rg_x, label="RgX", alpha=0.8)
    ax.plot(time, rg_y, label="RgY", alpha=0.8)
    ax.plot(time, rg_z, label="RgZ", alpha=0.8)

    ax.set_xlabel("Time (ps)", fontdict=font)
    ax.set_ylabel("Radius of Gyration (nm)", fontdict=font)
    ax.set_title(title, fontweight="bold")
    ax.legend(loc="best", fontsize=12)
    ax.grid(True)

    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")

    if show:
        plt.show()
    plt.close(fig)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze and plot GROMACS radius of gyration (.xvg) data."
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="gyrate.xvg",
        help="Path to the GROMACS .xvg file (default: gyrate.xvg)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="gyration_analysis.png",
        help="Output image file path (default: gyration_analysis.png)",
    )
    parser.add_argument(
        "-t",
        "--title",
        default="Radius of Gyration of 3FYR",
        help="Plot title (default: 'Radius of Gyration of 3FYR')",
    )
    parser.add_argument(
        "-w",
        "--window",
        type=int,
        default=0,
        help="Moving average window size in frames for Rg (0 disables, default: 0)",
    )
    parser.add_argument(
        "--no-show",
        action="store_true",
        help="Save the plot without opening an interactive window",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    time, rg, rg_x, rg_y, rg_z = load_xvg(args.input)

    print(f"Time range: {time[0]:.2f} - {time[-1]:.2f} ps ({len(time)} frames)")
    print("\nRadius of Gyration Overview (nm):")
    for name, arr in [("Rg", rg), ("RgX", rg_x), ("RgY", rg_y), ("RgZ", rg_z)]:
        stats = compute_stats(arr)
        print(
            f"  {name:<4} Mean = {stats['mean']:.4f}  "
            f"Std = {stats['std']:.4f}  "
            f"Min = {stats['min']:.4f}  "
            f"Max = {stats['max']:.4f}"
        )

    plot_gyration(
        time=time,
        rg=rg,
        rg_x=rg_x,
        rg_y=rg_y,
        rg_z=rg_z,
        output_path=args.output,
        title=args.title,
        window=args.window,
        show=not args.no_show,
    )


if __name__ == "__main__":
    main()
