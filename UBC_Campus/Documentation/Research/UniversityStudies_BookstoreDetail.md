# UBC Bookstore · lettering, entry and printed glass

`BookstoreDetail` in [UniversityStudies_BookstoreDetail](../../Scripts/UniversityStudies_BookstoreDetail.py)
supplements [BOOK](UniversityStudies_Bookstore.md) and
[BookDetailMall](UniversityStudies_BookDetail.md). Retire only the visual
mesh `Bookstore | Street lettering` in v069. This removes three old strings.
The building shell, every proxy, prior glazing, entry hardware, exterior
lighting and public furniture remain. Production is pending testing.

## Evidence for correcting the entrance

* The [July 2019 UBC Studios view from East Mall](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_Yj3jwE&heading=274&pitch=6&fov=52)
  at 49.2651664, −123.2502945, Garden (100.853, −329.584), resolves
  the jamb, narrow tubular pulls and partial door bank. Looking
  [towards the south](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_Yj3jwE&heading=243&pitch=5&fov=67)
  places the civic plate and raised white type on painted white brick,
  left of the entrance. The upper-case part measures about three
  visible courses. The taller letters reach roughly four.
* The [June 2022 UBC Studios approach](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh4eBjQE&heading=171&pitch=2&fov=23)
  from 49.2656031, −123.2506017 puts a second white wordmark on
  the glass return beneath the northeast corner. It also shows a
  paired café entry and a single leaf farther west. The [north
  exterior](https://bookstore.ubc.ca/cdn/shop/files/UBC-Bookstore-3-Photo-Credit-Ema-Peter-1_copy.jpg?v=1740425679&width=3500)
  supports retaining both north entries and the upper cantilever.
* Ema Peter's [east elevation](https://ubcproperties.com/wp-content/uploads/2023/08/UBC-Bookstore-1-Photo-Credit-Ema-Peter.jpg)
  clearly shows four silver leaves and the different letter heights.
  The [glass detail](https://ubcproperties.com/wp-content/uploads/2023/08/UBC-Bookstore-2-Photo-Credit-Ema-Peter-1536x878.jpg)
  resolves the dark cap strips and close-packed short words. The
  [architectural description](https://planning.ubc.ca/sites/default/files/2020-02/Project%20Description%20%2B%20LEED.pdf#page=4)
  identifies white brick, Douglas fir, clear anodized frames and frit.
* [UBC Properties Trust](https://ubcproperties.com/project/ubc-bookstore/)
  describes the alphabetical order. The [UBC bird-friendly design
  guide](https://sustain.ubc.ca/sites/default/files/files/BirdFriendlyGuidelines_revised2026.pdf#page=8)
  documents the dense treatment and source of the real vocabulary.
  Our new 540 groups of original paired words interleave with the 162
  v058 fragments and the coarser v020 baseline strokes. The density
  and alphabetic bands are interpretations. No book passages or
  photographs are incorporated into the mesh.

## Model fit and limits

The first pair centres on entrance row 526 at (96.733, −330.278).
The new second pair shares the frame at y −329.267 and ends at
−327.245. The four 1.011 m leaves are wider in aggregate than a
perspective estimate from the architectural photo. The GIS point may
describe the whole bank. The prior first pair, its hardware and the
collision plane constrain the layout. The old dark end plate forms a
transom panel over the short sidelight. The civic plate is now on the
exposed 3.717 m brick face. The raised assembly measures 2.542 m,
shorter than the approximate twelve-brick image estimate to leave
room for the plaque. Pin locations, cap profiles, the east glazing
wordmark's exact station and the door decal are inferred.

The return retains ten glass panels and the north face retains 17 over
15.019 m and 25.775 m respectively. The east photo appears to show
roughly twelve modules. Changing its divisions would require retiring
the combined curtain wall, joint and frit meshes that also serve other
facades. The new seals, drip edges and two-plane corner cap follow the
retained grid. New cameras `BookstoreStreet` and `BookstoreThreshold`
face the outer glazing and the east entrance from public pavement.
