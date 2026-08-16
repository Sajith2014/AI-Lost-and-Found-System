from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import torch

model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

print("CLIP model loaded successfully!")


def get_image_embedding(image_path):

    image = Image.open(image_path).convert("RGB")

    inputs = processor(images=image, return_tensors="pt")

    with torch.no_grad():
        image_features = model.get_image_features(**inputs).pooler_output

    image_features = image_features / image_features.norm(
        dim=-1, keepdim=True
    )

    return image_features


lost_embedding = get_image_embedding(
    "uploads/lost image for project.jpeg"
)

found_embedding = get_image_embedding(
    "uploads/found photo.jpeg"
)

similarity = torch.nn.functional.cosine_similarity(
    lost_embedding,
    found_embedding
)

print("Lost embedding shape:", lost_embedding.shape)
print("Found embedding shape:", found_embedding.shape)
print("Image similarity:", similarity.item())