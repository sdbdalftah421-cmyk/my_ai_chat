import pandas as pd
import matplotlib.pyplot as plt

table = pd.read_csv("houses.csv")
plt.plot(table["size"], table["price"], marker="o")
plt.xlabel("Size")
plt.ylabel("Price")
plt.show()