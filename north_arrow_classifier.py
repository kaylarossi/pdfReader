import os
import fitz
import pdfplumber
import torch
import torch.nn as nn
import torchvision.transforms as transforms
from torchvision import models, datasets
from torch.utils.data import DataLoader
from PIL import Image

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"


SITE_PATH = 'data/3 - Milford Ashley Furniture - Site Plans 1.16.26.pdf'


doc = fitz.open(SITE_PATH)
page = doc[1]
mat = fitz.Matrix(150/72, 150/72)
pix = page.get_pixmap(matrix=mat)
img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
print(f"Image size: {img.size}")
img.save('page1.png')

os.makedirs("debug_crops", exist_ok=True)

# win_h = 800
# win_w = 300
# stride_x = 400
# stride_y = 150
# img_w, img_h = img.size

# for y in range(0, img_h - win_h, stride_y):
#     for x in range(0, img_w - win_w, stride_x):
#         crop = img.crop((x, y, x + win_w, y + win_h))
#         crop.save(f"debug_crops/crop_{x}_{y}.png")






with pdfplumber.open(SITE_PATH) as pdf:
    page = pdf.pages[1]
    pil_img = page.to_image().original
    





transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])

train_data = datasets.ImageFolder('C:\\Users\\Kayla.Rossi\\AzureDev\\pdfReader\\data\\train', transform=transform)
train_loader = DataLoader(train_data, batch_size=32, shuffle=True)
val_data = datasets.ImageFolder('C:\\Users\\Kayla.Rossi\\AzureDev\\pdfReader\\data\\val', transform=transform)
val_loader = DataLoader(val_data, batch_size=32, shuffle=False)


model = models.mobilenet_v2(pretrained=True)
model.classifier[1] = torch.nn.Linear(in_features=1280, out_features=2)

for param in model.features.parameters():
    param.requires_grad = False

optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
criterion = nn.CrossEntropyLoss()

for epoch in range(10):
    model.train()
    for images, labels in train_loader:
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

    model.eval()
    val_loss = 0
    correct = 0
    total = 0
    with torch.no_grad():
        for images, labels in val_loader:
            outputs = model(images)
            loss = criterion(outputs, labels)
            val_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()

    print(f'Epoch {epoch+1}, Val Loss: {val_loss/len(val_loader)}, Accuracy: {correct/total}')

torch.save(model.state_dict(), 'north_arrow_classifier.pth')

# for inference need a sliding window

model = models.mobilenet_v2(pretrained=False)
model.classifier[1] = torch.nn.Linear(in_features=1280, out_features=2)
model.load_state_dict(torch.load('north_arrow_classifier.pth'))
model.eval()

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])

def sliding_window(image_path, window_size = (300, 800), stride = (75, 150), threshold=0.3):
    if isinstance(image_path, Image.Image):
        img = image_path
    else:
        img = Image.open(image_path).convert('RGB')
    img_width, img_height = img.size
    print(f"Image size: {img_width} x {img_height}")
    print(f"Window size: {window_size}")
    print(f"Y steps: {len(range(0, img_height - window_size[1], stride[1]))}")
    print(f"X steps: {len(range(0, img_width - window_size[0], stride[0]))}")
    for y in range(0, img_height - window_size[1], stride[1]):
        for x in range(0, img_width - window_size[0], stride[0]):
            window = img.crop((x, y, x + window_size[0], y + window_size[1]))
            input_tensor = transform(window).unsqueeze(0)
            with torch.no_grad():
                output = model(input_tensor)
                confidence = torch.softmax(output, dim=1)[0][1].item()
                print(f'Window at ({x}, {y}) confidence: {confidence:.2f}')
                if confidence > threshold:
                    print(f'North arrow detected at ({x}, {y}) with confidence {confidence:.2f}')
                    return True
                
    print('No north arrow detected.')
    return False

sliding_window(pil_img)

# img = Image.open("data\\train\\class1\\arrow0.png").convert("RGB")
# tensor = transform(img).unsqueeze(0)
# with torch.no_grad():
#     output = model(tensor)
#     probs = torch.softmax(output, dim=1)
#     print(probs)
#     print(train_data.class_to_idx)