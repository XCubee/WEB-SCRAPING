import scrapy


class BookspiderSpider(scrapy.Spider):
    name = 'bookspider'
    allowed_domains = ['books.toscrape.com']
    start_urls = ['http://books.toscrape.com/']

    def parse(self, response):
        books = response.css('article.product_pod')
        for book in books:
            relative_url = book.css('h3 a::attr(href)').get()
            if relative_url:
                yield response.follow(relative_url, callback=self.parse_book_page)

            yield {
                'name': book.css('h3 a::text').get(),
                'price': book.css('.product_price .price_color::text').get(),
                'url': book.css('h3 a::attr(href)').get(),
            }

        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def parse_book_page(self, response):
        yield {
            'title': response.css('.product_main h1::text').get(),
            'price': response.css('.product_main .price_color::text').get(),
            'availability': response.css('.product_main .availability::text').getall()[-1].strip(),
            'description': response.css('#product_description ~ p::text').get(),
            'category': response.css('ul.breadcrumb li a::text').getall()[2],
            'review_rating': response.css('.star-rating').attrib['class'].split()[-1],
            'upc': response.css('table.table.table-striped tr:nth-child(1) td::text').get(),
        }
