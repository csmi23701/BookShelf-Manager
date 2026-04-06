class Book:

    def __init__(self, number, title, author, genre, volume, status, finished, rating):

        self.number = int(number)
        self.title = title
        self.author = author
        self.genre = genre
        self.volume = int(volume) if volume else 0
        self.status = status
        self.finished = finished
        self.rating = int(rating)
        

    def to_list(self):

        return [
            self.number,
            self.title,
            self.author,
            self.genre,
            self.volume,
            self.status,
            self.finished,
            self.rating
        ]
    
    