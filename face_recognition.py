import numpy as np

def load_image_file(file):
    return np.zeros((100, 100, 3), dtype=np.uint8)

def face_locations(img, number_of_times_to_upsample=1, model="hog"):
    return []

def face_encodings(face_image, known_face_locations=None, num_jitters=1, model="small"):
    return []

def face_distance(face_encodings, face_to_compare):
    if len(face_encodings) == 0:
        return np.empty((0,))
    return np.zeros(len(face_encodings))

def compare_faces(known_face_encodings, face_encoding_to_check, tolerance=0.6):
    return [False] * len(known_face_encodings)
