import pickle
from pathlib import Path

import numpy as np
from pycisTopic.diff_features import (find_diff_features, find_highly_variable_features,
                                      impute_accessibility, normalize_scores)
from pycisTopic.topic_binarization import binarize_topics
from pycisTopic.utils import region_names_to_coordinates

project_dir = Path.home() / "multiome"
sample = "sample1"
n_cpu = 16
topics_dir = project_dir / "results" / "topics"
with open(topics_dir / f"{sample}_cistopic_obj.pkl", "rb") as fh:
    cistopic_obj = pickle.load(fh)

topics_otsu = binarize_topics(cistopic_obj, method="otsu")
topics_top_3k = binarize_topics(cistopic_obj, method="ntop", ntop=3000)

imputed_acc_obj = impute_accessibility(cistopic_obj, scale_factor=10**6)
normalized_imputed_acc_obj = normalize_scores(imputed_acc_obj, scale_factor=10**4)
variable_regions = find_highly_variable_features(normalized_imputed_acc_obj, min_disp=0.05,
                                                 min_mean=0.0125, max_mean=3, max_disp=np.inf,
                                                 n_bins=30, plot=False)
dars = find_diff_features(cistopic_obj, imputed_acc_obj, variable="celltype",
                          var_features=variable_regions, adjpval_thr=0.05, log2fc_thr=0,
                          n_cpu=n_cpu)

for set_type, region_sets in {"Topics_otsu": topics_otsu, "Topics_top_3k": topics_top_3k,
                              "DARs_cell_type": dars}.items():
    out_dir = topics_dir / "region_sets" / set_type
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, regions in region_sets.items():
        print(set_type, name, len(regions), "regions")
        if len(regions) == 0:
            continue
        coordinates = region_names_to_coordinates(regions.index)
        coordinates.sort_values(["Chromosome", "Start", "End"]).to_csv(
            out_dir / f"{name}.bed", sep="\t", header=False, index=False)
