from newsapi import NewsApiClient

# Init
newsapi = NewsApiClient(api_key='d64a1e57e3734c1a9d3e0cacf8d976d3')


print("Enter category \n1 : business,\n2 : entertainment,\n3 : general,\n4 : health,\n5 : science,\n6 : sports,\n7 : technology")

while True:
    category = input("Enter category: ")
    match category:
        case "1": 
            category = "business"
            break
        case "2":
            category = "entertainment"
            break
        case "3":
            category = "general"
            break
        case "4":
            category = "health"
            break
        case "5":
            category = "science"
            break
        case "6":
            category = "sports"
            break
        case "7":
            category = "technology"
            break
        case _:
            print("Invalid category. Please try again.")
            continue# /v2/top-headlines

country_list = ["ae","ar","at","au","be","bg","br","ca","ch","cn","co","cu","cz","de","eg","fr","gb","gr","hk","id","in","it","jp","kr","my","mx","nl","no","nz","ph","pl","pt","ro","ru","sa","sg","sk","th","tr","tw","ua","us","ve","za"]
while True:
    country = input("Enter country code (eg: in, us, gb): ")
    if country in country_list:
        print(f"Country code verified and set to: {country}")
        break
    else:
        print("Invalid country code. Please try again.")
        continue
top_headlines = newsapi.get_top_headlines(
    category=category,
    country=country,
    language='en')

    # business
    # entertainment
    # general
    # health
    # science
    # sports
    # technology

# # /v2/everything
# all_articles = newsapi.get_everything(q='GTA6',
#                                       sources='bbc-news,the-verge',
#                                       domains='bbc.co.uk,techcrunch.com',
#                                       from_param='2026-10-30T08:58:48',
#                                       to='2026-11-30T08:58:48',
#                                       language='en',
#                                       sort_by='relevancy',
#                                       page=1)

# /v2/top-headlines/sources
sources = newsapi.get_sources()

# print(top_headlines.articles)
# print(all_articles)
# print(sources)
count = 0
for article in top_headlines['articles']:
    print(f"\nArticle {count + 1}:")
    print(f"Title: {article['title']}")
    print(f"Description: {article['description']}\n\n")
    count += 1