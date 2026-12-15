"""Lower courtyard, west and north. DP25013 A101, A200, A205, A206, A305, A306."""
from WestStudies_LowerFour import LowerCourt, SCANS, STATUS

VIEWS = ('LowerFive','LowerSix')
FIVE = [(-537.391,-358.215),(-537.354,-311.793),
        (-553.764,-311.880),(-553.731,-358.248)]
SIX = [(-529.380,-320.249),(-470.245,-320.130),
       (-470.163,-304.021),(-529.385,-303.976)]


def build(scene):
    court = LowerCourt(scene,'Lower Mall 5 and 6','LowerNorthMall')
    # Tower 5. Local X runs up the campus grid toward University Boulevard.
    # The two stepped terraces belong to the opposite buildings.
    court.add(FIVE,'LMP5','VBL10463',46.145,79.,[(0,13)]*7,
              [(.582,.562),(7.147,.562),(7.147,1.271),(30.043,1.271),
               (30.043,3.012),(35.746,3.012),(35.746,2.809),
               (45.686,2.809),(45.686,15.408),(34.862,15.408),
               (34.862,14.527),(7.064,14.527),(7.064,15.42),(.582,15.42)],
              (4,2.38,606),
              [(VIEWS[0],-525.63,-326.32,(-537.36,-328.1,85.09),20.374)])
    # Tower 6. North walk-up units and a section of open colonnade at
    # the NE corner. East core stays fixed as the west end steps in.
    court.add(SIX,'LMP6','VBL10465',58.8,79.,
              [(0,16)]*3+[(1.555,15)]*4+[(4.26,15)]*3,
              [(.562,.541),(43.127,.541),(43.127,3.248),(57.919,3.248),
               (57.919,15.524),(48.156,15.524),(48.156,12.844),
               (39.144,12.844),(39.144,15.262),(12.428,15.262),
               (12.428,15.542),(.562,15.542)],(6,5.816,611),
              [(VIEWS[1],-494.369,-292.157,(-485.712,-304.093,85.371),21.447)])
    return court.report()
