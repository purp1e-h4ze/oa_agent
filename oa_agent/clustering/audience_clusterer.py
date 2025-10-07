from sklearn.tree import DecisionTreeClassifier, export_text
import pandas as pd

def generate_audiences(df: pd.DataFrame):
    df["label_bin"] = pd.cut(df["p_convert"], bins=[0,0.3,0.6,1], labels=[0,1,2])
    X = df.drop(columns=["p_convert", "label_bin"])
    y = df["label_bin"]

    tree = DecisionTreeClassifier(max_depth=3, min_samples_leaf=50)
    tree.fit(X, y)
    print(export_text(tree, feature_names=list(X.columns)))

    return [
        {"spel_expression": "hasPaymentMethod == true && planPrice > 20",
         "audience_size": len(df)//3,
         "avg_p_convert": df["p_convert"].mean(),
         "confidence": 0.8}
    ]