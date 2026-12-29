    else:
        note = "Public repo histories · Add owner token for combined totals"
    t(24,379,note,10,muted)
    t(747,379,"Less",10,muted)
    for i,c in enumerate(levels):
        el.append(f'<rect x="{774+i*13}" y="370" width="10" height="10" rx="2" fill="{c}"/>')
    t(863,379,"More",10,muted,400,"end")
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="392" viewBox="0 0 {W} 392" role="img" aria-label="{escape(login)} GitHub activity"><g font-family="Arial, sans-serif">{"".join(el)}</g></svg>'

def save(login, repos, langs, days, total, commits, today, public_commits=False, private_mode=False, restricted=0):
    for dark in (False, True):
        path=ROOT/"assets"/("activity-dark.svg" if dark else "activity-light.svg")
        path.write_text(render(login,repos,langs,days,total,commits,today,dark,public_commits,private_mode,restricted),encoding="utf-8")

def main():
    login=os.environ.get("GITHUB_REPOSITORY_OWNER","mdtalhadev1")
    owner_token=os.environ.get("PROFILE_STATS_TOKEN")
    if owner_token:
        now=datetime.now(timezone.utc)
        repos,langs,days,total,commits,restricted=private_stats(login,owner_token,now)
        save(login,repos,langs,days,total,commits,now.date(),private_mode=True,restricted=restricted)
        return
    # Do not overwrite a previously generated private-mode snapshot with public-only data.
    existing=ROOT/"assets"/"activity-dark.svg"
    if existing.exists() and "GitHub activity · Public + private" in existing.read_text():
        raise RuntimeError("PROFILE_STATS_TOKEN missing; keeping last combined snapshot.")
    token=os.environ.get("GITHUB_TOKEN")
    repos=public_repos(login,token)
    langs=Counter()
    for repo in repos:
        if not repo["fork"]:
            data,_=rest(repo["languages_url"],token)
            langs.update(data)
    days,total,_=contribution_data(login,token)
    today=datetime.now(timezone.utc).date()
    commits=repository_commit_total(repos,token,authenticated=False)
    save(login,repos,langs,days,total,commits,today)

if __name__=="__main__":
    main()
