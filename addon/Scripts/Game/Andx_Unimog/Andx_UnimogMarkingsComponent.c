enum Andx_EUnimogSymbol
{
	None,
	Frame,
	Medical,
	MedicalCentre,
	Transport,
	Supply,
	Signals,
	Engineers,
	Infantry,
	MechInfantry,
	Armour,
	Recon,
	Artillery,
	Headquarters,
	Maintenance
}

enum Andx_EUnimogEchelon
{
	None,
	Squad,
	Section,
	Platoon,
	Company,
	Battalion,
	Regiment
}

enum Andx_EUnimogEmblem
{
	Crystal,
	Cross,
	None
}

[ComponentEditorProps(category: "Andx/Unimog", description: "Emblem, number plate and tactical sign, editable per vehicle in the World Editor")]
class Andx_UnimogMarkingsComponentClass : ScriptComponentClass
{
}

//! Every character is its own small surface on the vehicle; this component gives each one the matching material.
//! It sits on the truck and also serves the attached parts with an Andx_UnimogPartComponent: box and doors carry emblems and a sign.
class Andx_UnimogMarkingsComponent : ScriptComponent
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.ComboBox, desc: "Emblem on white discs: red crystal, red cross or none", enumType: Andx_EUnimogEmblem, category: "Emblem"), RplProp(onRplName: "OnMarkingsChanged")]
	protected Andx_EUnimogEmblem m_eEmblem;

	[Attribute(defvalue: "435207", uiwidget: UIWidgets.EditBox, desc: "Six digits after 'Y-', spaces are ignored", category: "Number plate")]
	protected string m_sPlateNumber;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Both plates are covered with olive tape", category: "Number plate"), RplProp(onRplName: "OnMarkingsChanged")]
	protected bool m_bPlateTaped;

	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Material of a plate covered with tape", params: "emat", category: "Number plate")]
	protected ResourceName m_sTape;

	[Attribute(defvalue: "3", uiwidget: UIWidgets.ComboBox, desc: "Symbol in the frame", enumType: Andx_EUnimogSymbol, category: "Tactical sign")]
	protected Andx_EUnimogSymbol m_eSymbol;

	[Attribute(defvalue: "4", uiwidget: UIWidgets.ComboBox, desc: "Unit size, shown above the frame", enumType: Andx_EUnimogEchelon, category: "Tactical sign")]
	protected Andx_EUnimogEchelon m_eEchelon;

	[Attribute(defvalue: "2", uiwidget: UIWidgets.EditBox, desc: "Left of the frame, for example the company. Up to 2 characters, A-Z and 0-9", category: "Tactical sign")]
	protected string m_sLeft;

	[Attribute(defvalue: "", uiwidget: UIWidgets.EditBox, desc: "Right of the frame, for example platoon or battalion. Up to 3 characters, A-Z and 0-9", category: "Tactical sign")]
	protected string m_sRight;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Black instead of white, for light paint", category: "Tactical sign")]
	protected bool m_bDarkSign;

	protected static const float MAX_SPEED = 0.5; // m/s

	//------------------------------------------------------------------------------------------------
	static bool IsWreck(notnull IEntity vehicle)
	{
		SCR_DamageManagerComponent damage = SCR_DamageManagerComponent.Cast(vehicle.FindComponent(SCR_DamageManagerComponent));
		return damage && damage.IsDestroyed();
	}

	//------------------------------------------------------------------------------------------------
	static bool IsStanding(notnull IEntity vehicle)
	{
		Physics physics = vehicle.GetPhysics();
		return !physics || physics.GetVelocity().Length() < MAX_SPEED;
	}

	//------------------------------------------------------------------------------------------------
	//! Digits of the plate are black, the sign is white or black
	protected string Remap(notnull array<string> slots, string slot, string key)
	{
		if (!slots.Contains(slot)) // truck, box and doors have different ones
			return string.Empty;

		ResourceName material;
		if (m_bDarkSign)
			material = Andx_UnimogSignTable.Get(key + "_Dark");
		if (material.IsEmpty())
			material = Andx_UnimogSignTable.Get(key);
		if (material.IsEmpty())
			material = Andx_UnimogSignTable.Get("Sign_Blank");

		return string.Format("$remap '%1' '%2';", slot, material);
	}

	//------------------------------------------------------------------------------------------------
	protected string Character(string text, int index, string prefix)
	{
		if (index < 0 || index >= text.Length())
			return prefix + "Blank";

		return prefix + text.Substring(index, 1);
	}

	//------------------------------------------------------------------------------------------------
	protected string Clean(string text)
	{
		text.Replace(" ", "");
		text.ToUpper();
		return text;
	}

	//------------------------------------------------------------------------------------------------
	bool IsPlateTaped()
	{
		return m_bPlateTaped;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: cover both plates with tape, or remove it, for everybody
	void SetPlateTaped(bool taped)
	{
		if (taped == m_bPlateTaped)
			return;

		m_bPlateTaped = taped;
		Replication.BumpMe();
		OnMarkingsChanged();
	}

	//------------------------------------------------------------------------------------------------
	Andx_EUnimogEmblem GetEmblem()
	{
		return m_eEmblem;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: red crystal, red cross or none, for everybody
	void SetEmblem(Andx_EUnimogEmblem emblem)
	{
		if (emblem == m_eEmblem)
			return;

		m_eEmblem = emblem;
		Replication.BumpMe();
		OnMarkingsChanged();
	}

	//------------------------------------------------------------------------------------------------
	protected void OnMarkingsChanged()
	{
		ApplyAll(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	//! A part that was attached or restored asks its truck for its markings
	static void Mark(notnull IEntity part)
	{
		Andx_UnimogMarkingsComponent markings = Andx_UnimogMarkingsComponent.Cast(part.GetRootParent().FindComponent(Andx_UnimogMarkingsComponent));
		if (markings)
			markings.Apply(part);
	}

	//------------------------------------------------------------------------------------------------
	//! The truck and everything attached to it that carries markings
	protected void ApplyAll(notnull IEntity owner)
	{
		Apply(owner);
		for (IEntity child = owner.GetChildren(); child; child = child.GetSibling())
		{
			if (child.FindComponent(Andx_UnimogPartComponent))
				Apply(child);
		}
	}

	//------------------------------------------------------------------------------------------------
	//! For players who join later
	override bool RplSave(ScriptBitWriter writer)
	{
		writer.WriteBool(m_bPlateTaped);
		writer.WriteInt(m_eEmblem);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool RplLoad(ScriptBitReader reader)
	{
		bool taped;
		int emblem;
		if (!reader.ReadBool(taped) || !reader.ReadInt(emblem))
			return false;

		if (taped != m_bPlateTaped || emblem != m_eEmblem)
		{
			m_bPlateTaped = taped;
			m_eEmblem = emblem;
			OnMarkingsChanged();
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	void Apply(notnull IEntity owner)
	{
		VObject mesh = owner.GetVObject();
		if (!mesh)
			return;

		string materials[256];
		array<string> slots = {};
		for (int i = 0, count = mesh.GetMaterials(materials); i < count; i++)
		{
			slots.Insert(materials[i]);
		}

		string plate;
		if (!m_bPlateTaped)
			plate = Clean(m_sPlateNumber);

		string left = Clean(m_sLeft);
		string right = Clean(m_sRight);

		string remap = Remap(slots, "Sign_Symbol", "Symbol_" + typename.EnumToString(Andx_EUnimogSymbol, m_eSymbol));
		remap += Remap(slots, "Sign_Echelon", "Echelon_" + typename.EnumToString(Andx_EUnimogEchelon, m_eEchelon));

		// right-aligned, so that a single character stands next to the frame
		remap += Remap(slots, "Sign_Left1", Character(left, left.Length() - 2, "Sign_"));
		remap += Remap(slots, "Sign_Left2", Character(left, left.Length() - 1, "Sign_"));

		for (int i = 0; i < 3; i++)
		{
			remap += Remap(slots, "Sign_Right" + (i + 1).ToString(), Character(right, i, "Sign_"));
		}

		for (int i = 0; i < 6; i++)
		{
			remap += Remap(slots, "Plate_Digit" + (i + 1).ToString(), Character(plate, i, "Plate_"));
		}

		if (m_eEmblem == Andx_EUnimogEmblem.None)
			remap += Remap(slots, "Emblem", "Sign_Blank");
		else
			remap += Remap(slots, "Emblem", "Emblem_" + typename.EnumToString(Andx_EUnimogEmblem, m_eEmblem));

		if (m_bPlateTaped && !m_sTape.IsEmpty() && slots.Contains("Number_Plate"))
			remap += string.Format("$remap 'Number_Plate' '%1';", m_sTape);

		if (!remap.IsEmpty()) // steps and wrecks have none
			owner.SetObject(mesh, remap);
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		SetEventMask(owner, EntityEvent.INIT);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnInit(IEntity owner)
	{
		ApplyAll(owner);
	}

#ifdef WORKBENCH
	//------------------------------------------------------------------------------------------------
	override void _WB_OnInit(IEntity owner, inout vector mat[4], IEntitySource src)
	{
		ApplyAll(owner);
	}

	//------------------------------------------------------------------------------------------------
	//! Shows a changed value at once in the World Editor
	override bool _WB_OnKeyChanged(IEntity owner, BaseContainer src, string key, BaseContainerList ownerContainers, IEntity parent)
	{
		ApplyAll(owner);
		return false;
	}
#endif
}

//! At both number plates, from outside: cover both with tape, or remove it from both.
class Andx_UnimogPlateTapeAction : ScriptedUserAction
{
	[Attribute(defvalue: "1", desc: "True covers, false removes")]
	protected bool m_bTape;

	protected Andx_UnimogMarkingsComponent m_Markings;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Markings = Andx_UnimogMarkingsComponent.Cast(pOwnerEntity.FindComponent(Andx_UnimogMarkingsComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!m_Markings || !character || character.IsInVehicle() || Andx_UnimogMarkingsComponent.IsWreck(GetOwner()))
			return false;

		return m_Markings.IsPlateTaped() != m_bTape;
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (Andx_UnimogMarkingsComponent.IsStanding(GetOwner()))
			return true;

		SetCannotPerformReason("The vehicle must stand still");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! Checks again: two players may have started at the same time
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer() && CanBeShownScript(pUserEntity) && CanBePerformedScript(pUserEntity))
			m_Markings.SetPlateTaped(m_bTape);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_bTape)
			outName = "Tape over number plate";
		else
			outName = "Remove tape";

		return true;
	}
}
