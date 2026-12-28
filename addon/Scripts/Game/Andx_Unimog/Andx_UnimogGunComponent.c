[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Moves cover, handle, bolt, barrel, belt and box of the MG3 and the gunner's hands")]
class Andx_UnimogGunComponentClass : ScriptComponentClass
{
}

//! Something a hand can hold on to
enum Andx_EUnimogGunHold
{
	GRIP, // where the hands are while aiming
	HANDLE,
	COVER,
	BELT,
	BOX,
	LID
}

//! The game reloads the gun, this component only shows it. The server passes on when a reload starts, every computer with a picture moves the parts by itself.
//! All movements are relative to the pose of the model: x right, y up, z towards the muzzle.
class Andx_UnimogGunComponent : ScriptComponent
{
	[Attribute("0.0145", UIWidgets.EditBox, desc: "Distance of two rounds in the belt")]
	protected float m_fRoundPitch;

	[Attribute("0.044", UIWidgets.EditBox, desc: "Distance of the first round from the start of the belt's path")]
	protected float m_fFirstRound;

	[Attribute("", UIWidgets.EditBox, desc: "Path of the belt from the receiver into the box, seen from the post: x y z x y z ... (the game reads lists of points in prefabs wrongly)")]
	protected string m_sBeltPath;

	[Attribute("-0.008 0 -0.1955", UIWidgets.Coords, desc: "Bolt the gun tilts on, seen from the post")]
	protected vector m_vTiltAxis;

	protected static const int ROUNDS = 20;
	protected static const float NEAR = 80; // metres, further away nothing moves
	protected static const float SHOT_TIME = 0.045;
	protected static const float BOLT_TRAVEL = 0.05;
	protected static const float RECOIL = 0.012;
	protected static const float SLIDE = 0.014; // the whole gun in its sprung cradle, with hands and sights
	protected static const float HANDLE_TRAVEL = 0.13;
	protected static const float TIMELINE = 10; // seconds the tracks below are written for
	protected static const float NEW_BOX = 4.8; // from here on the belt is a full one

	// pairs of time and value
	protected static const ref array<float> HANDLE = {0.45, 0, 0.95, 1, 1.15, 1, 1.5, 0};
	protected static const ref array<float> COVER = {2.0, 0, 2.6, 82, 7.6, 82, 8.0, 0};
	protected static const ref array<float> BELT_OUT = {3.1, 0, 3.55, 1, 6.45, 1, 7.2, 0};
	protected static const ref array<float> LID = {2.8, 0, 3.0, 55, 3.55, 55, 3.7, -14, 6.05, -14, 6.3, 55, 7.2, 55, 7.35, 0};
	protected static const ref array<float> BOX_TIMES = {3.75, 4.1, 4.45, 4.8, 5.0, 5.35, 5.65, 5.95};
	protected static const ref array<vector> BOX_PLACES = {"0 0 0", "0 0.15 0", "-0.12 0.1 -0.25", "-0.1 -0.6 -0.3", "-0.1 -0.6 -0.3", "-0.12 0.1 -0.25", "0 0.15 0", "0 0 0"};
	protected static const ref array<float> RIGHT_TIMES = {0, 0.35, 1.5, 1.95};
	protected static const ref array<int> RIGHT_HOLDS = {Andx_EUnimogGunHold.GRIP, Andx_EUnimogGunHold.HANDLE, Andx_EUnimogGunHold.HANDLE, Andx_EUnimogGunHold.GRIP};
	protected static const ref array<float> LEFT_TIMES = {1.5, 1.95, 2.6, 2.8, 3.0, 3.1, 3.55, 3.75, 5.95, 6.05, 6.3, 6.45, 7.2, 7.55, 8.1, 8.7};
	protected static const ref array<int> LEFT_HOLDS = {Andx_EUnimogGunHold.GRIP, Andx_EUnimogGunHold.COVER, Andx_EUnimogGunHold.COVER, Andx_EUnimogGunHold.LID, Andx_EUnimogGunHold.LID, Andx_EUnimogGunHold.BELT, Andx_EUnimogGunHold.BELT, Andx_EUnimogGunHold.BOX, Andx_EUnimogGunHold.BOX, Andx_EUnimogGunHold.LID, Andx_EUnimogGunHold.LID, Andx_EUnimogGunHold.BELT, Andx_EUnimogGunHold.BELT, Andx_EUnimogGunHold.COVER, Andx_EUnimogGunHold.COVER, Andx_EUnimogGunHold.GRIP};

	// the left hand turned from the stock: palm down, fingers forward. REACH is the way from the wrist to what it holds
	protected static const vector PALM_DOWN = "2 -108 -69";
	protected static const vector REACH = "0.018 -0.014 0.117";

	[RplProp(onRplName: "OnReloading")]
	protected bool m_bReloading;

	protected float m_fReload = -1; // seconds on the timeline, below 0 nothing is going on
	protected float m_fDuration = TIMELINE;
	protected float m_fShot; // 1 right after a shot, runs to 0
	protected int m_iAmmo = -1;
	protected int m_iBelt; // rounds the belt shows: the game takes the old belt away as soon as a reload starts
	protected float m_fBeltGone;
	protected float m_fLastTilt = 1000;
	protected bool m_bSettled;

	protected TurretControllerComponent m_Turret;
	protected BaseWeaponComponent m_Weapon;
	protected bool m_bBones;
	protected ref map<string, int> m_mBones = new map<string, int>();
	protected ref array<vector> m_aBeltPath = {};
	protected float m_fBeltLength = 0.005;
	protected ref array<int> m_aBelt = {};
	protected ref array<vector> m_aBeltRest = {}; // place of every round in the model
	protected ref array<float> m_aBeltAngle = {};
	protected ref array<vector> m_aBent = {};

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode())
			GetGame().GetCallqueue().CallLater(Tick, 0, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	protected bool Find(notnull IEntity owner)
	{
		if (!m_Turret && owner.GetParent())
			m_Turret = TurretControllerComponent.Cast(owner.GetParent().FindComponent(TurretControllerComponent));

		if (!m_Weapon)
			m_Weapon = BaseWeaponComponent.Cast(owner.FindComponent(BaseWeaponComponent));

		return m_Turret && m_Weapon;
	}

	//------------------------------------------------------------------------------------------------
	protected bool FindBones(notnull IEntity owner)
	{
		if (m_bBones)
			return true;

		Animation animation = owner.GetAnimation();
		if (!animation || animation.GetBoneIndex("w_cover") == -1)
			return false; // the burnt model has none

		m_bBones = true;
		foreach (string name : {"w_turret_vertical", "w_gun", "w_cover", "w_handle", "w_bolt", "w_barrel", "w_trigger", "w_box", "w_lid", "w_hand_l", "w_hand_r"})
			m_mBones.Set(name, animation.GetBoneIndex(name));

		array<string> numbers = {};
		m_sBeltPath.Split(" ", numbers, true);
		for (int n = 0; n + 2 < numbers.Count(); n += 3)
			m_aBeltPath.Insert(Vector(numbers[n].ToFloat(), numbers[n + 1].ToFloat(), numbers[n + 2].ToFloat()));

		for (int p = 1; p < m_aBeltPath.Count(); p++)
			m_fBeltLength += vector.Distance(m_aBeltPath[p - 1], m_aBeltPath[p]);

		for (int i = 0; i < ROUNDS; i++)
		{
			string number = i.ToString();
			if (i < 10)
				number = "0" + number;

			m_aBelt.Insert(animation.GetBoneIndex("w_belt_" + number));
			vector place;
			float angle;
			Along(m_aBeltPath, m_fFirstRound + m_fRoundPitch * i, place, angle);
			m_aBeltRest.Insert(place);
			m_aBeltAngle.Insert(angle);
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	protected void OnReloading()
	{
		if (m_bReloading)
			m_fReload = 0;
	}

	//------------------------------------------------------------------------------------------------
	protected void Tick(IEntity owner)
	{
		if (!owner || !Find(owner))
			return;

		if (Replication.IsServer())
		{
			bool reloading = IsReloading();
			if (reloading != m_bReloading)
			{
				m_bReloading = reloading;
				Replication.BumpMe();
				OnReloading();
			}
		}

		if (System.IsConsoleApp() || !IsNear(owner) || !FindBones(owner))
			return;

		float time = GetGame().GetWorld().GetTimeSlice();
		CountShots(time);

		if (m_fReload >= 0)
		{
			m_fDuration = Math.Max(m_Turret.GetReloadDuration(), 1);
			m_fReload += time * TIMELINE / m_fDuration;
			// interrupted, or done
			if (m_fReload > TIMELINE || (!m_bReloading && m_fReload < 8.5))
				m_fReload = -1;

			m_bSettled = false;
		}

		float tilt = GetTilt(owner);
		if (m_bSettled && Math.AbsFloat(tilt - m_fLastTilt) < 0.05)
			return;

		m_fLastTilt = tilt;
		m_bSettled = m_fShot <= 0 && m_fReload < 0;
		Move(owner, tilt);
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsReloading()
	{
		return m_Turret.GetReloadingState() == ETurretReloadState.RELOADING;
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsNear(notnull IEntity owner)
	{
		vector camera[4];
		GetGame().GetWorld().GetCurrentCamera(camera);
		return vector.DistanceSq(camera[3], owner.GetOrigin()) < NEAR * NEAR;
	}

	//------------------------------------------------------------------------------------------------
	protected void CountShots(float time)
	{
		if (m_fShot > 0)
			m_fShot = Math.Max(0, m_fShot - time / SHOT_TIME);

		BaseMuzzleComponent muzzle = m_Weapon.GetCurrentMuzzle();
		if (!muzzle)
			return;

		int ammo = muzzle.GetAmmoCount();
		ShowRounds(ammo, time);
		if (ammo == m_iAmmo)
			return;

		if (m_iAmmo > ammo && m_iAmmo - ammo < 10 && m_fReload < 0)
			m_fShot = 1;

		m_iAmmo = ammo;
		m_bSettled = false;
	}

	//------------------------------------------------------------------------------------------------
	//! Many rounds gone at once are a reload about to start or to end, that belt stays until the reload has taken it out
	protected void ShowRounds(int ammo, float time)
	{
		if (m_fReload > NEW_BOX)
			m_iBelt = ROUNDS;

		if (m_fReload >= 0 || ammo == m_iBelt)
		{
			m_fBeltGone = 0;
			return;
		}

		m_fBeltGone += time;
		if (ammo < m_iBelt - 10 && m_fBeltGone < 1.5)
			return;

		m_iBelt = ammo;
		m_fBeltGone = 0;
		m_bSettled = false;
	}

	//------------------------------------------------------------------------------------------------
	//! \return angle of the gun in degrees, up is positive
	protected float GetTilt(notnull IEntity owner)
	{
		vector gun[4];
		owner.GetAnimation().GetBoneMatrix(m_mBones.Get("w_turret_vertical"), gun);
		return Math.Atan2(gun[2][1], Math.Sqrt(gun[2][0] * gun[2][0] + gun[2][2] * gun[2][2])) * Math.RAD2DEG;
	}

	//------------------------------------------------------------------------------------------------
	protected void Move(notnull IEntity owner, float tilt)
	{
		float t = m_fReload;
		float handle, cover, lid, pull;
		vector box;
		if (t >= 0)
		{
			handle = Track(HANDLE, t);
			cover = Track(COVER, t);
			lid = Track(LID, t);
			pull = Track(BELT_OUT, t);
			box = TrackPlace(BOX_TIMES, BOX_PLACES, t);
		}

		// the MG3 fires with an open bolt: it waits at the back while there is something to fire, and runs forward and back with every shot
		float bolt = 0;
		if (m_iAmmo > 0 || t > 0.95)
			bolt = 1;
		else
			bolt = handle;

		if (m_fShot > 0 && t < 0)
			bolt = Math.AbsFloat(2 * m_fShot - 1);

		float trigger = 0;
		if (m_fShot > 0)
			trigger = 14;

		Put(owner, "w_gun", "0 0 0", Vector(0, 0, -SLIDE * m_fShot));
		Put(owner, "w_handle", "0 0 0", Vector(0, 0, -HANDLE_TRAVEL * handle));
		Put(owner, "w_bolt", "0 0 0", Vector(0, 0, -BOLT_TRAVEL * bolt));
		Put(owner, "w_barrel", "0 0 0", Vector(0, 0, -RECOIL * m_fShot));
		Put(owner, "w_trigger", Vector(trigger, 0, 0), "0 0 0");
		Put(owner, "w_cover", Vector(cover, 0, 0), "0 0 0");
		Put(owner, "w_box", "0 0 0", box);
		Put(owner, "w_lid", Vector(0, 0, lid), box);
		MoveBelt(owner, tilt, pull, box);
		MoveHands(owner, tilt, handle, cover, lid, pull, box);
	}

	//------------------------------------------------------------------------------------------------
	//! The box hangs on the post and stays level, the feed goes up and down with the gun: the belt bends between them and takes more rounds out of the box
	protected void MoveBelt(notnull IEntity owner, float tilt, float pull, vector box)
	{
		m_aBent.Clear();
		foreach (vector point : m_aBeltPath)
		{
			float share = Smooth(Math.Clamp((point[0] + 0.21) / 0.15, 0, 1));
			m_aBent.Insert(vector.Lerp(point, Tilt(point, tilt), share));
		}

		float back = pull * 0.24 + m_fShot * m_fRoundPitch;
		foreach (int i, int bone : m_aBelt)
		{
			// the last rounds of a belt: what has been fired is gone from the far end. What is pushed back into the box lies on the bottom, out of sight
			float distance = m_fFirstRound + m_fRoundPitch * i + back;
			if (i >= m_iBelt || distance > m_fBeltLength)
			{
				owner.GetAnimation().SetBone(owner, bone, "0 0 0", "0 0 0", 0.001);
				continue;
			}

			vector place;
			float angle;
			Along(m_aBent, distance, place, angle);
			float share = Smooth(Math.Clamp((place[0] + 0.21) / 0.15, 0, 1));
			PutBone(owner, bone, Vector(-tilt * share, 0, angle - m_aBeltAngle[i]), place - m_aBeltRest[i] + box - Vector(0, 0, SLIDE * m_fShot * share), 1);
		}
	}

	//------------------------------------------------------------------------------------------------
	protected void MoveHands(notnull IEntity owner, float tilt, float handle, float cover, float lid, float pull, vector box)
	{
		vector right, leftHand, turn;
		if (m_fReload >= 0)
		{
			right = Hold(RIGHT_TIMES, RIGHT_HOLDS, "0.028 -0.068 -0.322", tilt, handle, cover, lid, pull, box);
			leftHand = Hold(LEFT_TIMES, LEFT_HOLDS, "-0.066 -0.056 -0.464", tilt, handle, cover, lid, pull, box);
			if (m_fReload > LEFT_TIMES[0])
				turn = PALM_DOWN * (Smooth(Math.Clamp((m_fReload - LEFT_TIMES[0]) / 0.45, 0, 1)) - Smooth(Math.Clamp((m_fReload - 8.1) / 0.6, 0, 1)));
		}

		Put(owner, "w_hand_r", "0 0 0", right);
		Put(owner, "w_hand_l", turn, leftHand);
	}

	//------------------------------------------------------------------------------------------------
	//! \param grip place of the wrist while aiming, seen from the bore
	//! \return how far the wrist is away from there
	protected vector Hold(notnull array<float> times, notnull array<int> holds, vector grip, float tilt, float handle, float cover, float lid, float pull, vector box)
	{
		int last = times.Count() - 1;
		if (m_fReload <= times[0] || m_fReload >= times[last])
			return vector.Zero;

		int i = 0;
		while (m_fReload > times[i + 1])
			i++;

		vector a = HoldPlace(holds[i], grip, tilt, handle, cover, lid, pull, box);
		vector b = HoldPlace(holds[i + 1], grip, tilt, handle, cover, lid, pull, box);
		return vector.Lerp(a, b, Smooth((m_fReload - times[i]) / (times[i + 1] - times[i]))) - grip;
	}

	//------------------------------------------------------------------------------------------------
	//! \return where the wrist is while the hand holds this part, seen from the bore of the gun
	protected vector HoldPlace(int hold, vector grip, float tilt, float handle, float cover, float lid, float pull, vector box)
	{
		const vector post = "0.008 -0.08 -0.076"; // from the bore to the origin of the model
		switch (hold)
		{
			case Andx_EUnimogGunHold.HANDLE:
				return Vector(0.075, -0.03, -0.235 - HANDLE_TRAVEL * handle);

			case Andx_EUnimogGunHold.COVER:
			{
				// middle of the cover, which turns about its hinge in front
				float a = cover * Math.DEG2RAD;
				vector arm = "0 0.02 -0.2"; // further back the hand would pass before the eyes
				return Vector(0, 0.047 + arm[1] * Math.Cos(a) - arm[2] * Math.Sin(a), -0.022 + arm[2] * Math.Cos(a) + arm[1] * Math.Sin(a)) - REACH;
			}

			case Andx_EUnimogGunHold.BELT:
			{
				vector place;
				float angle;
				Along(m_aBent, m_fFirstRound + pull * 0.24, place, angle);
				return Untilt(place, tilt) + post - REACH;
			}

			case Andx_EUnimogGunHold.BOX:
				return Untilt("-0.178 0.085 0.04" + box, tilt) + post - REACH;

			case Andx_EUnimogGunHold.LID:
			{
				// free edge of the lid, closed it rises by 14 degrees
				float a = (lid + 14) * Math.DEG2RAD;
				return Untilt(Vector(-0.253 + 0.14 * Math.Cos(a), 0.07 + 0.14 * Math.Sin(a), 0.04), tilt) + post - REACH;
			}
		}

		return grip;
	}

	//------------------------------------------------------------------------------------------------
	protected vector Tilt(vector point, float degrees)
	{
		vector arm = point - m_vTiltAxis;
		float s = Math.Sin(degrees * Math.DEG2RAD);
		float c = Math.Cos(degrees * Math.DEG2RAD);
		return m_vTiltAxis + Vector(arm[0], arm[1] * c + arm[2] * s, arm[2] * c - arm[1] * s);
	}

	//------------------------------------------------------------------------------------------------
	protected vector Untilt(vector point, float degrees)
	{
		return Tilt(point, -degrees);
	}

	//------------------------------------------------------------------------------------------------
	//! Place and direction (degrees) at a distance from the start of a line
	protected static void Along(notnull array<vector> path, float distance, out vector place, out float angle)
	{
		int last = path.Count() - 2;
		for (int i = 0; i <= last; i++)
		{
			vector step = path[i + 1] - path[i];
			float length = step.Length();
			if (distance <= length || i == last)
			{
				place = path[i] + step * (distance / length);
				angle = Math.Atan2(-step[1], -step[0]) * Math.RAD2DEG;
				return;
			}

			distance -= length;
		}
	}

	//------------------------------------------------------------------------------------------------
	protected static float Smooth(float x)
	{
		return x * x * (3 - 2 * x);
	}

	//------------------------------------------------------------------------------------------------
	protected static float Track(notnull array<float> track, float t)
	{
		int last = track.Count() - 2;
		if (t <= track[0])
			return track[1];

		for (int i = 0; i < last; i += 2)
		{
			if (t < track[i + 2])
				return Math.Lerp(track[i + 1], track[i + 3], Smooth((t - track[i]) / (track[i + 2] - track[i])));
		}

		return track[last + 1];
	}

	//------------------------------------------------------------------------------------------------
	protected static vector TrackPlace(notnull array<float> times, notnull array<vector> places, float t)
	{
		int last = times.Count() - 1;
		if (t <= times[0])
			return places[0];

		for (int i = 0; i < last; i++)
		{
			if (t < times[i + 1])
				return vector.Lerp(places[i], places[i + 1], Smooth((t - times[i]) / (times[i + 1] - times[i])));
		}

		return places[last];
	}

	//------------------------------------------------------------------------------------------------
	protected void Put(notnull IEntity owner, string bone, vector turn, vector shift)
	{
		PutBone(owner, m_mBones.Get(bone), turn, shift, 1);
	}

	//------------------------------------------------------------------------------------------------
	//! \param turn degrees about x (rear end up), y and z (counterclockwise seen from the butt). The game wants radians: yaw, pitch, roll clockwise
	protected void PutBone(notnull IEntity owner, int bone, vector turn, vector shift, float scale)
	{
		if (bone != -1)
			owner.GetAnimation().SetBone(owner, bone, Vector(turn[1], -turn[0], -turn[2]) * Math.DEG2RAD, shift, scale);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Tick);

		super.OnDelete(owner);
	}
}
