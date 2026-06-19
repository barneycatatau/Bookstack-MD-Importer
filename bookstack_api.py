
import requests

class BookStackAPI:
    def __init__(self,host,port,token_id,token_secret):
        self.base=f"http://{host}:{port}/api"
        self.headers={"Authorization":f"Token {token_id}:{token_secret}"}

    def _get(self,url):
        return requests.get(url,headers=self.headers,timeout=30)

    def _post(self,url,data):
        return requests.post(url,headers=self.headers,json=data,timeout=30)

    def _put(self,url,data):
        return requests.put(url,headers=self.headers,json=data,timeout=30)

    def shelves(self):
        return self._get(f"{self.base}/shelves").json()

    def books(self):
        return self._get(f"{self.base}/books").json()

    def chapters(self):
        return self._get(f"{self.base}/chapters").json()

    def pages(self):
        return self._get(f"{self.base}/pages").json()

    def ensure_shelf(self,name):
        data=self.shelves()
        for x in data.get("data",[]):
            if x["name"]==name:
                return x["id"]
        return self._post(f"{self.base}/shelves",{"name":name}).json()["id"]

    def ensure_book(self,name,shelf_id=None):
        data=self.books()
        for x in data.get("data",[]):
            if x["name"]==name:
                book_id=x["id"]
                if shelf_id:
                    self._attach_book_to_shelf(shelf_id,book_id)
                return book_id
        book_id=self._post(f"{self.base}/books",{"name":name}).json()["id"]
        if shelf_id:
            self._attach_book_to_shelf(shelf_id,book_id)
        return book_id

    def _attach_book_to_shelf(self,shelf_id,book_id):
        shelf=self._get(f"{self.base}/shelves/{shelf_id}").json()
        existing=[b["id"] for b in shelf.get("books",[])]
        if book_id not in existing:
            existing.append(book_id)
            self._put(f"{self.base}/shelves/{shelf_id}",{"books":existing})

    def ensure_chapter(self,name,book_id):
        data=self.chapters()
        for x in data.get("data",[]):
            if x["name"]==name and x["book_id"]==book_id:
                return x["id"]
        return self._post(f"{self.base}/chapters",{"name":name,"book_id":book_id}).json()["id"]

    def find_page(self,name):
        data=self.pages()
        for x in data.get("data",[]):
            if x["name"]==name:
                return x
        return None

    def create_page(self,name,markdown,book_id=None,chapter_id=None):
        payload={"name":name,"markdown":markdown}
        if chapter_id:
            payload["chapter_id"]=chapter_id
        else:
            payload["book_id"]=book_id
        return self._post(f"{self.base}/pages",payload).json()

    def update_page(self,page_id,name,markdown):
        return self._put(
            f"{self.base}/pages/{page_id}",
            {"name":name,"markdown":markdown}
        ).json()
