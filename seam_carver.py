import numpy as np
from scipy.ndimage import convolve


class SeamCarver:
    """
    Seam Carving using Shortest Path on a Directed Acyclic Graph (DAG).

    Graph model:
    - Vertex: each pixel (row, col)
    - Directed edges: from row i-1 to row i
    - Edge weight: energy of destination pixel
    """

    def __init__(self, image_array):
        self.original_image = image_array
        print(f"Loaded image with shape: {image_array.shape}")

        h, w, _ = self.original_image.shape
        self.rotated = h > w

        if self.rotated:
            self.work_image = np.rot90(image_array, k=-1)
        else:
            self.work_image = image_array.copy()

    # Energy calculation
    def calc_energy(self, img):
        """
        Computes node weights (energy) for each pixel.
        """
        filter_du = np.array([[1, 2, 1], [0, 0, 0], [-1, -2, -1]])
        filter_dv = np.array([[1, 0, -1], [2, 0, -2], [1, 0, -1]])

        filter_du = np.stack([filter_du] * 3, axis=2)
        filter_dv = np.stack([filter_dv] * 3, axis=2)

        img = img.astype(np.float32)
        grad_u = np.abs(convolve(img, filter_du))
        grad_v = np.abs(convolve(img, filter_dv))

        energy = (grad_u + grad_v).sum(axis=2)
        return energy

    # DAG Shortest Path
    def shortest_path_dag(self, img):
        """
        Computes the shortest path in a DAG from the top row
        to the bottom row.

        Returns:
        - dist[row, col]: shortest distance to node (row, col)
        - parent[row, col]: predecessor column index
        """
        rows, cols, _ = img.shape
        energy = self.calc_energy(img)

        # Distance array (inf initialization)
        dist = np.full((rows, cols), np.inf, dtype=np.float32)

        # Parent pointers for path reconstruction
        parent = np.zeros((rows, cols), dtype=int)

        # Source initialization
        # All nodes in row 0 are DAG sources
        for j in range(cols):
            dist[0, j] = energy[0, j]

        # Topological order relaxation
        # Implicit topological order: row 0 → row 1 → ... → row N
        for i in range(1, rows):
            for j in range(cols):

                # Incoming edges from previous row
                for prev_j in (j - 1, j, j + 1):
                    if 0 <= prev_j < cols:
                        candidate = dist[i - 1, prev_j] + energy[i, j]

                        # Relaxation step
                        if candidate < dist[i, j]:
                            dist[i, j] = candidate
                            parent[i, j] = prev_j

        return dist, parent

    # Path extraction
    def extract_shortest_path(self, dist, parent):
        """
        Backtracks the shortest path from the destination
        row to the source row.
        """
        rows, cols = dist.shape
        seam = []

        # Destination = minimum-distance node in last row
        j = np.argmin(dist[-1])

        for i in reversed(range(rows)):
            seam.append((i, j))
            j = parent[i, j]

        seam.reverse()
        return seam
    
    # Remove seam from graph 
    def remove_seam(self, img, seam):
        """
        Removes the nodes belonging to the shortest path
        from the image graph.
        """
        rows, cols, _ = img.shape
        mask = np.ones((rows, cols), dtype=bool)

        for i, j in seam:
            mask[i, j] = False

        mask = np.stack([mask] * 3, axis=2)
        return img[mask].reshape((rows, cols - 1, 3))

    # Carve one column (remove one seam)
    def carve_column(self):
        """
        Removes one vertical seam by solving a
        shortest-path-on-DAG problem.
        """
        dist, parent = self.shortest_path_dag(self.work_image)
        seam = self.extract_shortest_path(dist, parent)
        self.work_image = self.remove_seam(self.work_image, seam)
        return self.get_current_image()

    def get_current_image(self):
        """Return current image, undo rotation if needed"""
        if self.rotated:
            return np.rot90(self.work_image, k=1) 
        return self.work_image.copy()
