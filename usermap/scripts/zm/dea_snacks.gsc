// Snack machines. They take points and give you something out of a slot. It isn't always what you wanted.

#using scripts\codescripts\struct;

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;
#insert scripts\zm\_zm_utility.gsh;

#using scripts\zm\_zm_audio;
#using scripts\zm\_zm_score;
#using scripts\zm\_zm_utility;

#namespace dea_snacks;

#define SNACK_COST 500
#define SNACK_REST 25			// seconds before the same machine works again
#define FIZZ_SECONDS 20
#define FIZZ_SPEED 1.12
#define JACKPOT 1500

function start()
{
	foreach ( spot in struct::get_array( "snack_machine", "targetname" ) )
	{
		spot thread machine();
	}
}

// self = the spot in front of a machine
function machine()
{
	trig = Spawn( "trigger_radius_use", self.origin, 0, 48, 80 );
	trig TriggerIgnoreTeam();
	trig SetCursorHint( "HINT_NOICON" );

	while ( true )
	{
		trig SetHintString( "Hold ^3[{+activate}]^7 to try your luck at the snack machine [Cost: " + SNACK_COST + "]" );
		trig waittill( "trigger", player );

		if ( !zm_utility::is_player_valid( player ) || player zm_utility::in_revive_trigger() || IS_DRINKING( player.is_drinking ) )
		{
			continue;
		}

		if ( !player zm_score::can_player_purchase( SNACK_COST ) )
		{
			zm_utility::play_sound_at_pos( "no_purchase", trig.origin );
			player zm_audio::create_and_play_dialog( "general", "outofmoney" );
			wait 0.5;
			continue;
		}

		player zm_score::minus_to_player_score( SNACK_COST );
		zm_utility::play_sound_at_pos( "purchase", trig.origin );
		player snack();

		trig SetHintString( "Out of order. Give it a minute" );
		wait SNACK_REST;
	}
}

// self = a player
function snack()
{
	roll = RandomInt( 100 );

	if ( roll < 30 )
	{
		self IPrintLnBold( "Warm pop. You feel fast, and a bit sick" );
		self thread fizz();
	}
	else if ( roll < 55 )
	{
		self IPrintLnBold( "Gas station jerky. You feel a lot better" );
		self.health = self.maxhealth;
	}
	else if ( roll < 75 )
	{
		self IPrintLnBold( "A bag of grenades. They must have been next to the gum" );
		grenade = self zm_utility::get_player_lethal_grenade();

		if ( isdefined( grenade ) && self HasWeapon( grenade ) )
		{
			self SetWeaponAmmoClip( grenade, 4 );
		}
	}
	else if ( roll < 90 )
	{
		self IPrintLnBold( "Nothing. It kept your money" );
	}
	else
	{
		self IPrintLnBold( "Jackpot! Somebody else's change" );
		self zm_score::add_to_player_score( JACKPOT );
	}
}

// self = a player
function fizz()
{
	self notify( "new_fizz" );
	self endon( "new_fizz" );
	self endon( "disconnect" );

	self SetMoveSpeedScale( FIZZ_SPEED );
	wait FIZZ_SECONDS;
	self SetMoveSpeedScale( 1 );
}
