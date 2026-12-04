import React, {createContext, useContext, useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';
import {BrowserRouter, Link, Navigate, Route, Routes, useNavigate, useParams} from 'react-router-dom';
import './site.css';
import {options,Icon,Menu,Tools,Recent,rememberSearch} from './travel-tools';

const departments = {
  packages: 'Package Operations',
  flights: 'Flight Transit',
  hotels: 'Hotel Logistics',
  visas: 'Visa Support',
};
const AppContext = createContext();
let csrf = '';
function message(data) {
  if (typeof data === 'string') return data;
  return Object.entries(data || {}).map(([key, value]) =>
    [key === 'detail' || key === '__all__' ? '' : key.replaceAll('_', ' '), Array.isArray(value) ? value.join(' ') : value]
      .filter(Boolean).join(' — ')
  ).join('. ');
}
async function api(path, method = 'GET', data) {
  const options = {method, credentials: 'same-origin', headers: {Accept: 'application/json'}};
  if (method !== 'GET') options.headers['X-CSRFToken'] = csrf;
  if (data instanceof FormData) options.body = data;
  else if (data) {
    options.headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(data);
  }
  const res = await fetch(path, options);
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw Object.assign(new Error(message(body) || 'The request could not be completed.'), {status: res.status});
  if (body.csrf) csrf = body.csrf;
  return body;
}
class ErrorBoundary extends React.Component {
  state = {failed: false};
  static getDerivedStateFromError() { return {failed: true}; }
  render() {
    if (this.state.failed) return <main><h1>TPMS could not display this page</h1><button onClick={() => location.assign('/')}>Return to home</button></main>;
    return this.props.children;
  }
}
function useData(path) {
  const [state, set] = useState({});
  const [version, refresh] = useState(0);
  useEffect(() => {
    if (!path) return;
    let current = true;
    set({loading: true});
    api(path).then(data => {if (current) set({data});}).catch(error => {if (current) set({error});});
    return () => {current = false;};
  }, [path, version]);
  return {...state, refresh: () => refresh(n => n + 1)};
}
function State({state, children}) {
  if (state.error?.status === 404) return <NotFound />;
  if (state.error?.status === 403) return <Forbidden />;
  if (state.error) return <p role="alert">{state.error.message}</p>;
  return state.data ? children(state.data) : <p role="status">Loading…</p>;
}
function Guard({children}) {
  const {session} = useContext(AppContext);
  return session.username ? children : <Navigate to="/login" replace />;
}
function Forbidden() {
  return <><h1>Access restricted</h1><p>Your account does not have access to this record.</p><Link to="/dashboard">Return to dashboard</Link></>;
}
function NotFound() {
  return <><h1>Page not found</h1><p>Search the catalog or return to your dashboard.</p><Search action="/catalog/packages" /><Link to="/dashboard">Return to dashboard</Link></>;
}
const fallbackPhoto = '/static/img/dolomites.jpg';
const money = new Intl.NumberFormat('en-IN', {
  style: 'currency', currency: 'INR', maximumFractionDigits: 2,
});

function Search({action, search = '', label = 'Search catalog'}) {
  return <form key={search} action={action} className="search">
    <label>{label}<input type="search" name="q" maxLength={100} defaultValue={search} /></label>
    <button>Search</button>
  </form>;
}

function TravelPhoto({src, className, eager = false}) {
  return <img key={src} className={className} src={src || fallbackPhoto} alt="" loading={eager ? 'eager' : 'lazy'}
    onError={event => {
      if (event.currentTarget.getAttribute('src') !== fallbackPhoto) event.currentTarget.src = fallbackPhoto;
    }} />;
}

function JourneyCard({row}) {
  const {session}=useContext(AppContext);
  const go=useNavigate();
  const [wishMessage,setWishMessage]=useState('');
  return <article className="journey-card">
    <Link to={'/catalog/packages/' + row.id}>
      <TravelPhoto className="journey-photo" src={row.photo_url} />
      <div className="journey-copy">
        <p className="place-meta">{row.place} · {row.duration_days} days</p>
        <h3>{row.title}</h3>
        <div className="journey-bottom"><span>From <strong>{money.format(row.price)}</strong> / guest</span><span>View journey →</span></div>
      </div>
    </Link>
    <button className="wish-button" onClick={async()=>{if(!session.username){go("/login");return;}try{await api("/api/wishlist/","POST",{package:row.id});setWishMessage("Saved to wishlist");}catch(e){setWishMessage(e.message);}}}>♡ Save</button><small role="status">{wishMessage}</small>
  </article>;
}

function FlightSearch({search = {}}) {
  const go = useNavigate();
  const [origin, setOrigin] = useState(search.origin || '');
  const [destination, setDestination] = useState(search.destination || '');
  return <form className="flight-search" onSubmit={e => {e.preventDefault(); const p = new URLSearchParams(new FormData(e.currentTarget)); const url='/catalog/flights?'+p; rememberSearch(origin+' → '+destination, p.get('date') || 'Flexible dates',url); go(url);}}>
    <div className="flight-options"><span>One-way flights</span><label>Travellers <select name="passengers" defaultValue={search.passengers || '1'}>{Array.from({length:9},(_,i)=><option key={i+1}>{i+1}</option>)}</select></label><span>All listed cabins</span></div>
    <div className="flight-fields"><label>From<input name="origin" placeholder="Departure city" value={origin} onChange={e=>setOrigin(e.target.value)} /></label><button className="swap" type="button" aria-label="Swap cities" onClick={()=>{setOrigin(destination);setDestination(origin);}}>⇄</button><label>To<input name="destination" placeholder="Destination city" value={destination} onChange={e=>setDestination(e.target.value)} /></label><label>Depart<input name="date" type="date" defaultValue={search.date || ''}/></label><button className="flight-submit">Search flights</button></div>
  </form>;
}
function FlightResults({search, state, path, page}) {
  const go = useNavigate();
  const update = (key,value) => go(path+'?'+new URLSearchParams({...search,[key]:value,page:1}));
  const time = v => new Date(v).toLocaleTimeString('en-IN',{hour:'2-digit',minute:'2-digit',timeZone:'Asia/Kolkata'});
  const date = v => new Date(v).toLocaleDateString('en-IN',{day:'numeric',month:'short',timeZone:'Asia/Kolkata'});
  return <><h1 className="flight-title">Find flights for your next trip</h1><FlightSearch key={location.search} search={search}/><p className="demo-note">Compare sample flights from the Northbound database. No live airline inventory or ticketing.</p><div className="flight-results"><aside className="flight-filters"><h2>Filters</h2><label>Stops<select value={search.stops || ''} onChange={e=>update('stops',e.target.value)}><option value="">Any stops</option><option value="direct">Nonstop only</option></select></label><Link to={path}>Clear all filters</Link></aside><section><div className="results-top"><h2>Available flights</h2><label>Sort by<select value={search.sort || ''} onChange={e=>update('sort',e.target.value)}><option value="">Earliest departure</option><option value="price">Lowest price</option><option value="latest">Latest departure</option></select></label></div><State state={state}>{data=><><p className="demo-note">{data.count} matching flights · Times shown in IST</p>{data.results.map(row=>{const mins=Math.round((new Date(row.arrival)-new Date(row.departure))/60000);return <article className="flight-result" key={row.id}><div className="carrier"><strong>{row.airline_name}</strong><small>{row.flight_number}</small></div><div className="flight-times"><div><strong>{time(row.departure)}</strong><span>{row.origin}</span><small>{date(row.departure)}</small></div><div className="flight-line"><small>{Math.floor(mins/60)}h {mins%60}m</small><i></i><small>{row.stop_count ? row.stop_count+' stop(s)' : 'Nonstop'}</small></div><div><strong>{time(row.arrival)}</strong><span>{row.destination}</span><small>{date(row.arrival)}</small></div></div><div className="fare"><strong>{money.format(row.price)}</strong><small>per traveller · {row.seats_available} seats</small><Link className="button" to={path+'/'+row.id}>View flight</Link></div></article>})}{!data.count && <article>No matching flights. Try different cities or leave the date blank.</article>}<Pagination results={data} path={path} search={search} page={page}/></>}</State></section></div></>;
}
function Home() {
 const packages=useData('/api/catalog/packages/');
 return <><section className="nb-hero"><div><p className="kicker">NORTHBOUND TRAVEL / DISCOVER THE WORLD</p><h1>Compare travel deals.<br/>Find your next escape<span>.</span></h1><div className="nb-tabs">{options.slice(0,5).map(([label,url,icon])=><Link key={label} to={url}><i><Icon name={icon}/></i>{label}</Link>)}</div><FlightSearch/><p className="demo-note">Academic demo · Search local flight, hotel and tour listings</p></div><div className="nb-mosaic">{['bali','jaipur','goa','manali'].map(x=><TravelPhoto key={x} src={'/static/img/'+x+'.jpg'}/>)}</div></section><Recent/><section className="nb-section nb-deals"><div className="collection-head"><h2>Travel deals for your next escape</h2><Link to="/tools/explore">Explore more →</Link></div><State state={packages}>{data=><div className="nb-four">{[...data.results].sort((a,b)=>+a.price-+b.price).slice(0,4).map(row=><JourneyCard key={row.id} row={row}/>)}</div>}</State></section><section className="nb-section"><h2>For travel pros</h2><div className="nb-four">{[['Plan with AI','planner','spark','Build a sample itinerary'],['Best Time to Travel','timing','clock','Compare listed fares'],['Explore','explore','globe','Discover trips on your budget'],['Trips','/dashboard','case','Manage all your bookings']].map(([label,url,icon,desc])=><Link className="nb-pro" key={label} to={url.startsWith('/')?url:'/tools/'+url}><strong>{label}</strong><small>{desc}</small><div><Icon name={icon}/></div></Link>)}</div></section></>;
}
function title(row) {
  return row.title || row.name || row.flight_number || [row.country, row.visa_type].filter(Boolean).join(' ');
}
function Pagination({results, path, search, page}) {
  const href = n => path+'?'+new URLSearchParams({...search, page: n});
  return <nav aria-label="Pagination" className="pagination">
    {results.previous && <Link to={href(page-1)}>Previous</Link>}<span>Page {page}</span>
    {results.next && <Link to={href(page+1)}>Next</Link>}
  </nav>;
}
function Catalog() {
  const {dept} = useParams();
  const search = Object.fromEntries(new URLSearchParams(location.search));
  const page = Math.max(1, Number(search.page) || 1);
  const path = '/catalog/'+dept;
  const state = useData('/api'+path+'/?'+new URLSearchParams({...search, page}));
  if (dept === 'flights') return <FlightResults search={search} state={state} path={path} page={page}/>;
  return <><h1>{departments[dept] || 'Catalog'}</h1><Search action={path} search={search.q} label={dept === 'packages' ? 'Search by city, country or trip' : 'Search catalog'} />
    <State state={state}>{results => <><div className={dept === 'packages' ? 'grid journey-grid' : 'grid'}>{results.results.map(row =>
      dept === 'packages' ? <JourneyCard key={row.id} row={row} /> : <article key={row.id}><h2><Link to={path+'/'+row.id}>{title(row)}</Link></h2>
      <p>{row.summary || row.description || row.documents_needed || row.origin+' → '+row.destination}</p>
      {(row.price || row.fee) && <p>₹{row.price || row.fee}</p>}</article>)}</div>
    {!results.results.length && <p>No matching listings.</p>}
    <Pagination results={results} path={path} search={search} page={page} /></>}</State></>;
}
const fields = {
  packages: [['departure_date','Departure date','date'], ['guests','Guests','number']],
  flights: [['passengers','Passengers','number']],
  hotels: [['check_in','Check-in','date'], ['check_out','Check-out','date'], ['guests','Guests','number']],
  visas: [['applicant_name','Applicant name','text'], ['passport_number','Passport number','text'], ['intended_travel_date','Travel date','date']],
};
function Fields({items}) {
  return items.map(([name, label, type]) => <label key={name}>{label}<input name={name} type={type} required min={type === 'number' ? 1 : undefined} defaultValue={type === 'number' ? 1 : undefined} /></label>);
}
function Details({row, exclude = []}) {
  return <dl>{Object.entries(row).filter(([key,value]) => !exclude.includes(key) && value !== null && typeof value !== 'object')
    .map(([key,value]) => <React.Fragment key={key}><dt>{key.replaceAll('_',' ')}</dt><dd>{String(value)}</dd></React.Fragment>)}</dl>;
}
function JourneyDetails({row}) {
  return <>
    <div className="trip-heading">
      <Link to="/catalog/packages">← All journeys</Link>
      <h1>{row.title}</h1>
      <p className="place-meta">{row.place} · {row.duration_days} days</p>
    </div>
    <figure className="trip-photo">
      <TravelPhoto className="trip-banner" src={row.photo_url} eager />
      {row.photo_source && <figcaption><a href={row.photo_source}>Photo source and credits</a></figcaption>}
    </figure>
    <div className="trip-layout">
      <div>
        <h2>About this journey</h2>
        <p>{row.summary}</p>
        <h2>Day by day</h2>
        {row.itinerary?.length ? row.itinerary.map(day => <article className="trip-day" key={day.day}>
          <p className="place-meta">Day {day.day}</p>
          <h3>{day.title}</h3>
          <p>{day.details}</p>
        </article>) : <p>Detailed itinerary coming soon.</p>}
      </div>
      <aside className="trip-reserve">
        <h2>{money.format(row.price)} <small>per guest</small></h2>
        <p>{row.available_slots ? <>{row.available_slots} places remaining</> : 'This journey is fully booked.'}</p>
        {row.available_slots > 0 && <Link className="button" to={'/book/packages/' + row.id}>Request booking →</Link>}
      </aside>
    </div>
  </>;
}

function CatalogRecord() {
  const {dept,id} = useParams();
  const state = useData('/api/catalog/'+dept+'/'+id+'/');
  return <State state={state}>{row => dept === 'packages' ? <JourneyDetails row={row} /> : <>
    <h1>{title(row)}</h1>
    <Details row={row} exclude={['id','title','name']} />
    {row.transits?.map((stop,i) => <article key={i}><h3>{stop.airport}</h3><p>{stop.layover_minutes} minutes. {stop.notes}</p></article>)}
    {dept === 'hotels' ? row.rooms.map(room => <article key={room.id}><h3>{room.room_type}</h3><p>₹{room.nightly_rate} per night · up to {room.capacity} guests</p><Link className="button" to={'/book/hotels/'+room.id}>Reserve room</Link></article>)
      : <Link className="button" to={'/book/'+dept+'/'+id}>{dept === 'visas' ? 'Apply for support' : 'Reserve'}</Link>}</>}</State>;
}
function ActionForm({children, onSubmit, label, multipart = false}) {
  const [error,setError] = useState('');
  const [busy,setBusy] = useState(false);
  async function submit(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setBusy(true);
    setError('');
    try {await onSubmit(multipart ? form : Object.fromEntries(form));}
    catch (failure) {setError(failure.message);}
    finally {setBusy(false);}
  }
  return <form className="panel" onSubmit={submit}>{children}{error && <p role="alert">{error}</p>}<button disabled={busy}>{busy ? 'Submitting…' : label}</button></form>;
}
function Book() {
  const {dept,id} = useParams();
  const go = useNavigate();
  if (!fields[dept]) return <NotFound />;
  return <><h1>{dept === 'visas' ? 'Apply for visa support' : 'Request a reservation'}</h1>
    <ActionForm label="Submit request" onSubmit={async data => {
      await api('/api/submit/'+dept+'/'+(dept === 'visas' ? '' : id+'/'),'POST', dept === 'visas' ? {...data,requirement:id} : data);
      go('/dashboard');
    }}><Fields items={fields[dept]} />
    {dept === 'visas' && <p>We use your passport number to review this request. Use dummy data for the academic demo. <Link to="/privacy">Read the privacy notice</Link>.</p>}</ActionForm></>;
}
function Auth({register = false}) {
  const {setSession} = useContext(AppContext);
  const go = useNavigate();
  return <><h1>{register ? 'Create an account' : 'Sign in'}</h1><ActionForm label={register ? 'Register' : 'Sign in'}
    onSubmit={async data => {setSession(await api('/api/session/','POST',{...data,action:register?'register':'login'}));go('/dashboard');}}>
    <Fields items={register ? [['username','Username','text'],['first_name','First name','text'],['email','Email','email'],['password1','Password','password'],['password2','Confirm password','password']]
      : [['username','Username','text'],['password','Password','password']]} />
    {register && <label className="check"><input type="checkbox" name="accept_terms" value="yes" required />I accept the <Link to="/terms">Terms and Conditions</Link> and have read the <Link to="/privacy">Privacy Notice</Link>.</label>}
  </ActionForm></>;
}
function Dashboard() {
  const state = useData('/api/dashboard/');
  const {session} = useContext(AppContext);
  return <><h1>My bookings</h1><div className="actions"><Link to="/catalog/packages">Book a tour</Link><Link to="/privacy/requests">Privacy requests</Link>
    {session.departments.map(dept => <Link to={'/operations/'+dept} key={dept}>{departments[dept]} ledger</Link>)}</div>
    <State state={state}>{data => <div className="grid">{Object.entries(data).map(([dept,section]) =>
      <article key={dept}><h2>{departments[dept]} <small>{section.count}</small></h2>
        {section.recent.map(row => <p key={row.id}>{dept === 'visas' ? <Link to={'/applications/'+row.id}>Application #{row.id}</Link> : 'Request #'+row.id} · {row.status}{row.total_price && ' · ₹'+row.total_price}</p>)}
        {!section.count && <p>No requests yet.</p>}</article>)}</div>}</State></>;
}
function Application() {
  const {id} = useParams();
  const path = '/api/applications/'+id+'/';
  const state = useData(path);
  return <State state={state}>{row => <><h1>Visa application #{id}</h1><Details row={row} exclude={['id']} />
    <h2>Status history</h2>{row.history.map((entry,i) => <p key={i}>{entry.status} · {entry.note}</p>)}
    <h2>Documents</h2>{row.documents.map(doc => <p key={doc.url}><a href={doc.url}>{doc.title}</a></p>)}
    <ActionForm label="Upload document" multipart onSubmit={async data => {await api(path,'POST',data);state.refresh();}}>
      <Fields items={ [['title','Document name','text']] } /><label>Demo file (PDF, JPG or PNG, up to 5 MB)<input name="file" type="file" accept=".pdf,.jpg,.jpeg,.png" required /></label>
    </ActionForm></>}</State>;
}
function Operations() {
  const {dept,id} = useParams();
  const search = Object.fromEntries(new URLSearchParams(location.search));
  const page = Math.max(1, Number(search.page) || 1);
  const path = '/operations/'+dept;
  const url = '/api/ops/'+dept+'/'+(id ? id+'/' : '?'+new URLSearchParams({...search,page}));
  const state = useData(url);
  return <><h1>{departments[dept] || 'Department'} ledger</h1>
    {!id && <form action={path} className="search"><label>Status<input name="status" defaultValue={search.status || ''} /></label><button>Filter</button></form>}
    <State state={state}>{data => {
      if (!id) return <><ul>{data.results.map(row => <li key={row.id}><Link to={path+'/'+row.id}>Record #{row.id}</Link> · {row.status}</li>)}</ul>
        {!data.count && <p>No matching records.</p>}<Pagination results={data} path={path} search={search} page={page} /></>;
      const next = {pending:['confirmed','cancelled'],confirmed:['cancelled'],submitted:['review'],review:['approved','rejected']}[data.status] || [];
      return <><Details row={data} />{next.length > 0 && <ActionForm label="Update status" onSubmit={async body => {await api(url,'PATCH',body);state.refresh();}}>
        <label>Next status<select name="status">{next.map(value => <option key={value}>{value}</option>)}</select></label></ActionForm>}<Link to={path}>Back to ledger</Link></>;
    }}</State></>;
}
function Privacy() {
  const {session} = useContext(AppContext);
  return <><h1>Privacy Notice</h1><p>TPMS uses account details to sign you in, contact information to identify your account, and reservation details to track your requests. Visa support uses applicant information and supporting documents to review your request. Use fictional details and dummy documents for this academic environment.</p>
    <p>Records remain in the local database until the operator removes them. Essential cookies keep your session and protect forms. TPMS does not load analytics or marketing trackers in this client. Your cookie preference is stored in your browser.</p>
    <p>Ask the operator for access, corrections, erasure or grievance handling through <Link to="/privacy/requests">Privacy requests</Link>. {session.privacy_contact && <>Operator contact: {session.privacy_contact}.</>}</p></>;
}
function PrivacyRequests() {
  const path = '/api/privacy/requests/';
  const [page,setPage] = useState(1);
  const state = useData(path+'?page='+page);
  return <><h1>Privacy requests</h1><ActionForm label="Submit request" onSubmit={async body => {await api(path,'POST',body);setPage(1);state.refresh();}}>
    <label>Request type<select name="kind"><option value="access">Access my data</option><option value="correction">Correct my data</option><option value="erasure">Erase my data</option><option value="grievance">Raise a grievance</option></select></label>
    <label>Details<textarea name="details" maxLength={2000} /></label></ActionForm>
    <State state={state}>{data => <>{data.results.map(row => <article key={row.id}><h3>{row.kind} · {row.status}</h3><p>{row.response || row.details}</p></article>)}
      {data.previous && <button onClick={() => setPage(page-1)}>Previous</button>} {data.next && <button onClick={() => setPage(page+1)}>Next</button>}</>}</State></>;
}
function Terms() {
  return <><h1>Terms and Conditions</h1><p>Use a demo account and fictional data. You are responsible for activity performed with your credentials. Automated scraping, malicious submissions and attempts to access another person’s records are prohibited.</p>
    <p>TPMS records requests for academic demonstration. It does not issue tickets, transfer money, or make visa decisions. The application is provided as available. Project and third-party assets remain subject to their respective ownership and licences.</p>
    <p>Applicable law governs use. Disputes are subject to the competent courts in Bengaluru, Karnataka, where applicable.</p></>;
}
function Cookies() {
  const [choice,setChoice] = useState(() => localStorage.getItem('tpms-cookies') || '');
  function save(value) {localStorage.setItem('tpms-cookies',value);setChoice(value);}
  return <>{!choice && <aside className="cookies" aria-label="Cookie preferences"><p>Essential cookies support sign-in and form security. Optional analytics and marketing are disabled.</p><button onClick={() => save('essential')}>Continue with essential cookies</button></aside>}
    <button className="quiet" onClick={() => {localStorage.removeItem('tpms-cookies');setChoice('');}}>Cookie preferences</button></>;
}
function App() {
  const [session,setSession] = useState(null);
  const [menu,setMenu]=useState(false);
  const [error,setError] = useState('');
  const go = useNavigate();
  useEffect(() => {api('/api/session/').then(setSession).catch(err => setError(err.message));}, []);
  if (!session) return <main><h1>Northbound Travel</h1><p role="status">{error || 'Connecting to the travel database…'}</p>{error && <button onClick={() => location.reload()}>Retry</button>}</main>;
  const protect = node => <Guard>{node}</Guard>;
  return <AppContext.Provider value={{session,setSession}}>
    <header className="nb-header"><button className="nb-menu" aria-label="Open navigation" aria-expanded={menu} onClick={()=>setMenu(!menu)}>☰</button><Link className="brand" to="/">northbound<span>.</span><small>Travel &amp; Experiences</small></Link><Link className="nb-ask" to="/tools/planner"><Icon name="spark"/> Ask AI</Link><span className="nb-release">2026 EDITION</span><span className="nb-currency">INR ₹</span>
      {session.superuser && <a href="/admin/packages/destination/">Manage places</a>}{session.username ? <><Link to="/dashboard">My bookings</Link><button onClick={async () => {try {setSession(await api('/api/session/','POST',{action:'logout'}));go('/');} catch (err) {setError(err.message);}}}>Sign out</button></> : <><Link to="/login">Sign in</Link><Link to="/register">Register</Link><a className="nb-admin-link" href="/admin/">Staff login</a></>}
    </header><Menu open={menu} close={()=>setMenu(false)}/><main>{error && <p role="alert">{error}</p>}<Routes>
      <Route path="/" element={<Home />} /><Route path="/tools/:tool" element={<Tools api={api} signedIn={!!session.username} useData={useData} State={State} JourneyCard={JourneyCard} money={money}/>}/><Route path="/catalog/:dept" element={<Catalog />} /><Route path="/catalog/:dept/:id" element={<CatalogRecord />} />
      <Route path="/login" element={<Auth key="login" />} /><Route path="/register" element={<Auth key="register" register />} />
      <Route path="/dashboard" element={protect(<Dashboard />)} /><Route path="/book/:dept/:id" element={protect(<Book />)} />
      <Route path="/applications/:id" element={protect(<Application />)} /><Route path="/operations/:dept" element={protect(<Operations />)} /><Route path="/operations/:dept/:id" element={protect(<Operations />)} />
      <Route path="/terms" element={<Terms />} /><Route path="/privacy" element={<Privacy />} /><Route path="/privacy/requests" element={protect(<PrivacyRequests />)} />
      <Route path="*" element={<NotFound />} />
    </Routes></main><footer><div className="nb-footer"><div><strong>Company</strong><Link to="/">Northbound Travel</Link><Link to="/catalog/packages">Tour packages</Link></div><div><strong>Contact</strong><Link to="/tools/feedback">Feedback</Link><Link to="/catalog/visas">Visa support</Link></div><div><strong>Travel tools</strong><Link to="/tools/timing">Best time to travel</Link><Link to="/tools/explore">Explore</Link></div></div><Link to="/terms">Terms and Conditions</Link><Link to="/privacy">Privacy Notice</Link><Cookies /><Link to="/privacy/requests">Privacy / grievance requests</Link>{session.privacy_contact && <span>Privacy contact: {session.privacy_contact}</span>}{session.superuser && <a href="/admin/">Django administration</a>}</footer>
  </AppContext.Provider>;
}
createRoot(document.getElementById('root')).render(<ErrorBoundary><BrowserRouter><App /></BrowserRouter></ErrorBoundary>);
