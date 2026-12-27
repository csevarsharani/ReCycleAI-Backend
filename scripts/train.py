
import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

SERVER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVER_ROOT))

import tensorflow as tf
from tensorflow.keras import Model
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.callbacks import (
    EarlyStopping,
    ModelCheckpoint,
    ReduceLROnPlateau,
)
from tensorflow.keras.layers import (
    Dense,
    Dropout,
    GlobalAveragePooling2D,
    Input,
    RandomContrast,
    RandomFlip,
    RandomRotation,
    RandomZoom,
    Rescaling,
)
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.preprocessing import image_dataset_from_directory

from app.ml.labels import SUPPORTED_CATEGORIES


def parse_args():
    parser = argparse.ArgumentParser(
        description="Train ReCycleAI MobileNetV2 waste classifier."
    )
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--learning-rate", type=float, default=0.0003)
    parser.add_argument(
        "--model-path",
        type=Path,
        default=Path("models/waste_classifier.keras"),
    )
    parser.add_argument(
        "--labels-path",
        type=Path,
        default=Path("models/class_labels.json"),
    )
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def build_model(num_classes, learning_rate):
    inputs = Input(shape=(224, 224, 3))

    augmentation = tf.keras.Sequential(
        [
            RandomFlip("horizontal"),
            RandomRotation(0.08),
            RandomZoom(0.10),
            RandomContrast(0.10),
        ],
        name="data_augmentation",
    )

    x = augmentation(inputs)
    x = Rescaling(1.0 / 127.5, offset=-1)(x)

    base_model = MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights="imagenet",
    )
    base_model.trainable = False

    x = base_model(x, training=False)
    x = GlobalAveragePooling2D()(x)
    x = Dropout(0.30)(x)
    outputs = Dense(num_classes, activation="softmax")(x)

    model = Model(inputs, outputs)

    model.compile(
        optimizer=Adam(learning_rate=learning_rate),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    return model


def calculate_class_weights(file_paths):
    counts = Counter(
        Path(file_path).parent.name.lower()
        for file_path in file_paths
    )

    total = sum(counts.values())
    number_of_classes = len(SUPPORTED_CATEGORIES)

    class_weights = {}

    for index, category in enumerate(SUPPORTED_CATEGORIES):
        count = counts.get(category, 0)

        if count == 0:
            raise ValueError(
                f"No training images found for class: {category}"
            )

        class_weights[index] = total / (number_of_classes * count)

    print("\nTraining images per class:")
    for category in SUPPORTED_CATEGORIES:
        print(f"  {category}: {counts[category]}")

    print("\nCalculated class weights:")
    for index, category in enumerate(SUPPORTED_CATEGORIES):
        print(f"  {category}: {class_weights[index]:.4f}")

    return class_weights


def main():
    args = parse_args()

    tf.keras.utils.set_random_seed(args.seed)

    train_dir = args.dataset / "train"
    validation_dir = args.dataset / "validation"

    if not train_dir.exists() or not validation_dir.exists():
        raise FileNotFoundError(
            "Dataset must contain train and validation folders."
        )

    print("Loading training dataset...")

    train_ds = image_dataset_from_directory(
        train_dir,
        class_names=SUPPORTED_CATEGORIES,
        image_size=(224, 224),
        batch_size=args.batch_size,
        label_mode="categorical",
        shuffle=True,
        seed=args.seed,
    )

    print("Loading validation dataset...")

    validation_ds = image_dataset_from_directory(
        validation_dir,
        class_names=SUPPORTED_CATEGORIES,
        image_size=(224, 224),
        batch_size=args.batch_size,
        label_mode="categorical",
        shuffle=False,
    )

    class_weights = calculate_class_weights(train_ds.file_paths)

    weights_tensor = tf.constant(
        [
            class_weights[index]
            for index in range(len(SUPPORTED_CATEGORIES))
        ],
        dtype=tf.float32,
    )

    def apply_sample_weights(images, labels):
        sample_weights = tf.reduce_sum(
            labels * weights_tensor,
            axis=1,
        )
        return images, labels, sample_weights

    train_ds = train_ds.map(
        apply_sample_weights,
        num_parallel_calls=tf.data.AUTOTUNE,
    )

    train_ds = train_ds.prefetch(tf.data.AUTOTUNE)
    validation_ds = validation_ds.prefetch(tf.data.AUTOTUNE)

    model = build_model(
        num_classes=len(SUPPORTED_CATEGORIES),
        learning_rate=args.learning_rate,
    )

    model.summary()

    args.model_path.parent.mkdir(parents=True, exist_ok=True)
    args.labels_path.parent.mkdir(parents=True, exist_ok=True)

    callbacks = [
        ModelCheckpoint(
            filepath=str(args.model_path),
            monitor="val_loss",
            save_best_only=True,
            verbose=1,
        ),
        EarlyStopping(
            monitor="val_loss",
            patience=4,
            restore_best_weights=True,
            verbose=1,
        ),
        ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=2,
            min_lr=1e-7,
            verbose=1,
        ),
    ]

    print("\nStarting model training...\n")

    history = model.fit(
        train_ds,
        validation_data=validation_ds,
        epochs=args.epochs,
        callbacks=callbacks,
    )

    model.save(args.model_path)

    with open(args.labels_path, "w", encoding="utf-8") as file:
        json.dump(SUPPORTED_CATEGORIES, file, indent=4)

    print("\nTraining completed successfully!")
    print(f"Model saved at: {args.model_path}")
    print(f"Labels saved at: {args.labels_path}")

    best_accuracy = max(history.history["val_accuracy"])
    print(f"Best validation accuracy: {best_accuracy:.4f}")


if __name__ == "__main__":
    main()
