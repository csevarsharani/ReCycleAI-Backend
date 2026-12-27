import argparse
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

SERVER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVER_ROOT))

from tensorflow.keras import Model
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
from tensorflow.keras.layers import Dense, Dropout, GlobalAveragePooling2D, Input
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.preprocessing import image_dataset_from_directory

from app.ml.labels import SUPPORTED_CATEGORIES


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train a CPU MobileNetV2 waste classifier.")
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--learning-rate", type=float, default=0.0003)
    parser.add_argument("--model-path", type=Path, default=Path("models/waste_classifier.keras"))
    parser.add_argument("--labels-path", type=Path, default=Path("models/class_labels.json"))
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def build_model(input_size: int, learning_rate: float) -> Model:
    base = MobileNetV2(
        include_top=False,
        weights="imagenet",
        input_shape=(input_size, input_size, 3),
    )
    base.trainable = False
    inputs = Input(shape=(input_size, input_size, 3))
    x = base(inputs, training=False)
    x = GlobalAveragePooling2D()(x)
    x = Dropout(0.2)(x)
    outputs = Dense(len(SUPPORTED_CATEGORIES), activation="softmax")(x)
    model = Model(inputs, outputs)
    model.compile(
        optimizer=Adam(learning_rate=learning_rate),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def main() -> None:
    args = parse_args()
    train_dir = args.dataset / "train"
    validation_dir = args.dataset / "validation"
    if not train_dir.is_dir() or not validation_dir.is_dir():
        raise SystemExit("Dataset must contain train/ and validation/ directories.")

    common = {
        "labels": "inferred",
        "class_names": SUPPORTED_CATEGORIES,
        "label_mode": "categorical",
        "batch_size": args.batch_size,
        "image_size": (224, 224),
    }
    train = image_dataset_from_directory(
        train_dir, shuffle=True, seed=args.seed, **common
    )
    validation = image_dataset_from_directory(
        validation_dir, shuffle=False, **common
    )
    train = train.map(lambda image, label: (image / 127.5 - 1.0, label))
    validation = validation.map(lambda image, label: (image / 127.5 - 1.0, label))

    model = build_model(224, args.learning_rate)
    args.model_path.parent.mkdir(parents=True, exist_ok=True)
    args.labels_path.parent.mkdir(parents=True, exist_ok=True)
    callbacks = [
        EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True),
        ModelCheckpoint(str(args.model_path), monitor="val_loss", save_best_only=True),
    ]
    model.fit(
        train,
        validation_data=validation,
        epochs=args.epochs,
        callbacks=callbacks,
        verbose=2,
    )
    model.save(args.model_path)
    args.labels_path.write_text(
        json.dumps(SUPPORTED_CATEGORIES, indent=2), encoding="utf-8"
    )
    print(f"Saved model to {args.model_path}")
    print(f"Saved labels to {args.labels_path}")


if __name__ == "__main__":
    main()
