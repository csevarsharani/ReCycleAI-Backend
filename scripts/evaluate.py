import argparse
import json
from pathlib import Path

from sklearn.metrics import classification_report, confusion_matrix
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image_dataset_from_directory


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate a trained waste classifier.")
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--model", type=Path, default=Path("models/waste_classifier.keras"))
    parser.add_argument("--labels", type=Path, default=Path("models/class_labels.json"))
    parser.add_argument("--output", type=Path, default=Path("evaluation"))
    parser.add_argument("--batch-size", type=int, default=32)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    labels = json.loads(args.labels.read_text(encoding="utf-8"))
    model = load_model(args.model)
    dataset = image_dataset_from_directory(
        args.dataset,
        labels="inferred",
        class_names=labels,
        label_mode="categorical",
        batch_size=args.batch_size,
        image_size=(224, 224),
        shuffle=False,
    )
    
    probabilities = model.predict(dataset, verbose=0)
    predicted = probabilities.argmax(axis=1)
    actual = []
    for _, label in dataset:
        actual.extend(label.numpy().argmax(axis=1).tolist())

    report = classification_report(actual, predicted, target_names=labels, output_dict=True)
    matrix = confusion_matrix(actual, predicted, labels=list(range(len(labels))))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "classification_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    (args.output / "confusion_matrix.json").write_text(
        json.dumps(matrix.tolist(), indent=2), encoding="utf-8"
    )
    print(json.dumps({"accuracy": report["accuracy"], "labels": labels}, indent=2))


if __name__ == "__main__":
    main()
