# city.b64 is the window view as text: the project folder adds data to JPEG files when they are saved, which would change the build.
s = open('page.html').read().replace('__CITY__', 'data:image/jpeg;base64,' + ''.join(open('city.b64').read().split()))
open('index.html', 'w').write(s)
print(len(s))
