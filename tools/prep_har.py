import numpy as np
R = "data/uci_har/UCI HAR Dataset"
def load(sp):
    n = ("total_acc_x", "total_acc_y", "total_acc_z", "body_gyro_x", "body_gyro_y", "body_gyro_z")
    X = np.stack([np.loadtxt(f"{R}/{sp}/Inertial Signals/{k}_{sp}.txt") for k in n], -1).astype(np.float32)
    return X, np.loadtxt(f"{R}/{sp}/y_{sp}.txt").astype(int) - 1, np.loadtxt(f"{R}/{sp}/subject_{sp}.txt").astype(int)
Xtr, ytr, st = load("train"); Xte, yte, se = load("test")
mu, sd = Xtr.mean((0, 1)), Xtr.std((0, 1))
np.savez("data/har_6ch.npz", Xtr=(Xtr - mu) / sd, ytr=ytr, str=st, Xte=(Xte - mu) / sd, yte=yte, ste=se, mu=mu, sd=sd)
print(Xtr.shape, Xte.shape, np.bincount(ytr), np.bincount(yte), len(set(st)), len(set(se)))