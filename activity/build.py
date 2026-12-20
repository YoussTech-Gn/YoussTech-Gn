"""Write assets/activity.svg and assets/activity-phone.svg from today's public numbers."""
from brand import save
from card import DESKTOP, PHONE, card
from data import fetch

data = fetch()
save('activity', card(data, DESKTOP))
save('activity-phone', card(data, PHONE))
print(sum(data['days'].values()), 'contributions,', data['pull_requests'], 'pull requests')
