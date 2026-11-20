import numpy as np, tensorflow as tf, csv, os
from sklearn.metrics import confusion_matrix
L = tf.keras.layers
d = np.load("data/har_6ch.npz")
X, y, sub, Xte, yte = d["Xtr"], d["ytr"], d["str"], d["Xte"], d["yte"]
va = np.isin(sub, np.unique(sub)[::7])
def build():
    i = tf.keras.Input((128, 6))
    x = L.MaxPool1D(2)(L.Conv1D(32, 5, activation="relu")(i))
    x = L.MaxPool1D(2)(L.Conv1D(64, 5, activation="relu")(x))
    x = L.GlobalAveragePooling1D()(L.Conv1D(64, 3, activation="relu")(x))
    return tf.keras.Model(i, L.Dense(6)(x))
os.makedirs("models/modelB", exist_ok=True); os.makedirs("results", exist_ok=True)
rows, best = [], (-1, None, None)
for seed in (0, 1, 2):
    tf.keras.utils.set_random_seed(seed)
    m = build()
    m.compile(tf.keras.optimizers.Adam(1e-3), tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True), metrics=["accuracy"])
    m.fit(X[~va], y[~va], validation_data=(X[va], y[va]), epochs=40, batch_size=64, verbose=0,
          callbacks=[tf.keras.callbacks.EarlyStopping(patience=6, restore_best_weights=True)])
    v = m.evaluate(X[va], y[va], verbose=0)[1]; t = m.evaluate(Xte, yte, verbose=0)[1]
    print(f"seed {seed}: val={v:.4f} teste={t:.4f}"); rows.append([seed, v, t])
    if v > best[0]: best = (v, m, seed)
a = [r[2] for r in rows]
print(f"teste: {np.mean(a):.4f} ± {np.std(a):.4f} | salvo: seed {best[2]} (escolhido pela validação)")
m = best[1]; m.save("models/modelB/modelB_fp32.keras"); m.summary()
cm = confusion_matrix(yte, np.argmax(m.predict(Xte, verbose=0), 1)); print(cm)
np.savetxt("results/e2_confusion.csv", cm, fmt="%d", delimiter=",")
with open("results/e2_train.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["seed", "val_acc", "test_acc"]); w.writerows(rows)