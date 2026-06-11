from ultralytics import YOLO

model = YOLO("best.pt")

results = model.predict("test.jpg")

r = results[0]

print("Names:", model.names)

for box in r.boxes:
    print(
        "Class:", int(box.cls[0]),
        "Name:", model.names[int(box.cls[0])],
        "Conf:", float(box.conf[0])
    )