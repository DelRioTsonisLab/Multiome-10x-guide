import pickle
from pathlib import Path

from pycisTopic.clust_vis import cell_topic_heatmap, plot_topic
from pycisTopic.lda_models import evaluate_models

project_dir = Path.home() / "multiome"
sample = "sample1"
select_model = None
topics_dir = project_dir / "results" / "topics"
with open(topics_dir / f"{sample}_cistopic_obj.pkl", "rb") as fh:
    cistopic_obj = pickle.load(fh)
with open(topics_dir / f"{sample}_models.pkl", "rb") as fh:
    models = pickle.load(fh)

model = evaluate_models(models, select_model=select_model, return_model=True, plot=False,
                        save=str(topics_dir / f"{sample}_model_selection.pdf"))
cistopic_obj.add_LDA_model(model)
print(model.n_topic, "topics")

cistopic_obj.projections["cell"]["UMAP_WNN"] = cistopic_obj.cell_data[["umap_1", "umap_2"]]
plot_topic(cistopic_obj, reduction_name="UMAP_WNN", target="cell", num_columns=5,
           save=str(topics_dir / f"{sample}_topics_umap.png"))
cell_topic_heatmap(cistopic_obj, variables=["celltype"], scale=False, figsize=(10, 10),
                   save=str(topics_dir / f"{sample}_topics_heatmap.png"))

with open(topics_dir / f"{sample}_cistopic_obj.pkl", "wb") as fh:
    pickle.dump(cistopic_obj, fh)
